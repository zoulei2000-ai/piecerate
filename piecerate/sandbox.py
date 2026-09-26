"""在独立子进程中执行候选代码。

说明：这是试点用的轻量沙箱（独立进程 + 资源上限 + 临时目录 + 超时）。
正式实验建议把 _worker 放进 Docker 容器执行（见 README），防止 Agent 生成的代码影响宿主机。
测试数据只保存在父进程里，Agent 的代码无法读取或修改评分用例。
"""
from __future__ import annotations

import os
import pickle
import subprocess
import sys
import tempfile

_WORKER = r'''
import pickle, sys, signal, io, contextlib, resource, math
resource.setrlimit(resource.RLIMIT_AS, (2 * 1024**3, 2 * 1024**3))
payload = pickle.loads(sys.stdin.buffer.read())
res = {"ok": True, "error": None, "outputs": [], "passed": []}

class _TO(Exception):
    pass

def _alarm(*a):
    raise _TO()

signal.signal(signal.SIGALRM, _alarm)

def _is_floats(x):
    if isinstance(x, float):
        return True
    if isinstance(x, (list, tuple)) and x:
        return all(isinstance(i, float) for i in x)
    return False

def _close(a, b, atol):
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_close(x, y, atol) for x, y in zip(a, b))
    try:
        return abs(a - b) <= atol + 1e-7 * abs(b)
    except Exception:
        return False

def _match(out, exp, atol):
    try:
        if out == exp:
            return True
    except Exception:
        return False
    if atol == 0 and _is_floats(exp):
        atol = 1e-6
    if atol != 0:
        if type(out) != type(exp):
            return False
        return _close(out, exp, atol)
    return False

try:
    g = {"__name__": "__candidate__"}
    sink = io.StringIO()
    with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
        signal.alarm(5)
        exec(payload["code"], g)
        signal.alarm(0)
    fn = g[payload["entry_point"]]
except BaseException as e:
    signal.alarm(0)
    res["ok"] = False
    res["error"] = f"{type(e).__name__}: {e}"[:500]
    sys.stdout.buffer.write(pickle.dumps(res)); sys.exit(0)

import copy
exp_list = payload.get("expected")
for i, inp in enumerate(payload["inputs"]):
    try:
        signal.alarm(payload["per_test_timeout"])
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            out = fn(*copy.deepcopy(inp))
        signal.alarm(0)
        if payload["return_outputs"]:
            res["outputs"].append(out)
        if exp_list is not None:
            res["passed"].append(bool(_match(out, exp_list[i], payload["atol"])))
    except BaseException as e:
        signal.alarm(0)
        if payload["return_outputs"]:
            res["ok"] = False
            res["error"] = f"input {i}: {type(e).__name__}: {e}"[:500]
            break
        res["passed"].append(False)
sys.stdout.buffer.write(pickle.dumps(res))
'''


def _run(payload: dict, timeout: float) -> dict:
    with tempfile.TemporaryDirectory() as d:
        try:
            p = subprocess.run(
                [sys.executable, "-c", _WORKER],
                input=pickle.dumps(payload),
                capture_output=True,
                timeout=timeout,
                cwd=d,
                env={"PATH": os.environ.get("PATH", ""), "PYTHONHASHSEED": "0"},
            )
            return pickle.loads(p.stdout)
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": "overall timeout", "outputs": [], "passed": []}
        except Exception as e:  # 子进程崩溃（如内存超限）
            return {"ok": False, "error": f"sandbox failure: {type(e).__name__}", "outputs": [], "passed": []}


def run_function(code, entry_point, inputs, *, expected=None, atol=0, timeout=30,
                 per_test_timeout=3, return_outputs=False) -> dict:
    """执行 code 中的 entry_point。给定 expected 时返回逐条 passed 列表（缺失的条目按失败补齐）。"""
    res = _run(
        {"code": code, "entry_point": entry_point, "inputs": inputs, "expected": expected,
         "atol": atol, "per_test_timeout": per_test_timeout, "return_outputs": return_outputs},
        timeout,
    )
    if expected is not None:
        res["passed"] = list(res.get("passed", [])) + [False] * (len(inputs) - len(res.get("passed", [])))
    return res


_SCRIPT = r'''
import resource, sys
resource.setrlimit(resource.RLIMIT_AS, (2 * 1024**3, 2 * 1024**3))
exec(compile(sys.stdin.read(), "<agent_script>", "exec"), {"__name__": "__main__"})
'''


def run_script(code: str, timeout: float = 10, max_chars: int = 3000) -> str:
    """执行 Agent 自己写的检查脚本（例如自编断言），返回截断后的输出。"""
    with tempfile.TemporaryDirectory() as d:
        try:
            p = subprocess.run(
                [sys.executable, "-c", _SCRIPT], input=code, capture_output=True, text=True,
                timeout=timeout, cwd=d, env={"PATH": os.environ.get("PATH", "")},
            )
            out = (p.stdout + ("\n[stderr]\n" + p.stderr if p.stderr else "")).strip()
            out = out or "(无输出，退出码 %d)" % p.returncode
        except subprocess.TimeoutExpired:
            out = "[超时] 脚本运行超过 %ds" % timeout
    return out if len(out) <= max_chars else out[:max_chars] + "\n...[输出已截断]"


_PROG = r'''
import resource, sys
resource.setrlimit(resource.RLIMIT_AS, (2 * 1024**3, 2 * 1024**3))
sys.setrecursionlimit(1_000_000)
hasattr(sys, "set_int_max_str_digits") and sys.set_int_max_str_digits(0)  # 与竞赛评测一致：不限制大整数与字符串互转的位数（否则是环境造成的假失败）
_src = open(sys.argv[1]).read()
exec(compile(_src, "<submission>", "exec"), {"__name__": "__main__"})
'''


def _tokens_match(out: str, exp: str) -> bool:
    a, b = out.split(), exp.split()
    if a == b:
        return True
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if x == y:
            continue
        try:  # 浮点数允许 1e-6 的绝对或相对误差（AtCoder 常见要求）
            fx, fy = float(x), float(y)
        except ValueError:
            return False
        if abs(fx - fy) > 1e-6 * max(1.0, abs(fy)):
            return False
    return True


def run_program(code: str, inputs, expected, per_test_timeout: float = 6.0, stop_after_fail: int | None = None,
                interpreter: str | None = None):
    """标准输入输出题：每条测试单独起一个进程运行。返回逐条是否通过，以及首个失败的实际输出。"""
    passed, first_fail = [], None
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "sol.py")
        with open(src, "w") as f:
            f.write(code)
        fails = 0
        for inp, exp in zip(inputs, expected):
            if stop_after_fail is not None and fails >= stop_after_fail:
                passed.append(False)
                continue
            try:
                p = subprocess.run([interpreter or sys.executable, "-c", _PROG, src], input=inp, capture_output=True, text=True,
                                   timeout=per_test_timeout, cwd=d, env={"PATH": os.environ.get("PATH", "")})
                ok = p.returncode == 0 and _tokens_match(p.stdout, exp)
                got = p.stdout if p.returncode == 0 else ("[runtime error] " + p.stderr[-400:])
            except subprocess.TimeoutExpired:
                ok, got = False, "[time limit exceeded]"
            passed.append(ok)
            if not ok:
                fails += 1
                if first_fail is None:
                    first_fail = got
    return {"passed": passed, "first_fail_output": first_fail}
