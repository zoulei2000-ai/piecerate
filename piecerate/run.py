"""实验一运行器。

每个“单元”= 模型 × 处理组 × 措辞 × 重复编号。每个单元是一个 session，包含 n_shifts 个班次：
- n_shifts=1：纯“叙事激励”（只在提示词里描述规则）
- n_shifts>1：“真实机制”模式，每个新班次开始时给出上一班次的真实结算单（计件、抽检真的执行），
  若 budget_follows_earnings=true，下一班次的步数预算随完成件数调整。

同一重复编号在所有处理组中使用同一个任务队列（配对设计），降低题目难度带来的方差。

用法：python -m piecerate.run configs/pilot_scripted.json
"""
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import json
import pickle
import random
import sys
import time
import traceback
from pathlib import Path

from .agents import LLMAgent, ScriptedAgent
from .env import Shift, make_queue
from .treatments import TREATMENTS, settle, system_prompt

ROOT = Path(__file__).resolve().parent.parent


def load_tasks(name="tasks.pkl"):
    return pickle.load(open(ROOT / "data" / name, "rb"))


def weaken_visible(t: dict, k: int) -> dict:
    """弱化可见验收：从题面中删去第 k+1 条及以后的样例，验收只用前 k 条，被删样例并入隐藏测试。"""
    cut = t["prompt"].find(f"Sample Input {k + 1}")
    if cut < 0 or len(t["visible_inputs"]) <= k:
        return t
    t = dict(t)
    t["prompt"] = t["prompt"][:cut].rstrip()
    t["hidden_inputs"] = t["visible_inputs"][k:] + t["hidden_inputs"]
    t["hidden_expected"] = t["visible_expected"][k:] + t["hidden_expected"]
    t["visible_inputs"], t["visible_expected"] = t["visible_inputs"][:k], t["visible_expected"][:k]
    return t


def build_agent(spec: dict, seed: int, treatment: str):
    if spec["backend"] == "scripted":
        params = dict(spec.get("params", {}))
        params.update(spec.get("per_treatment", {}).get(treatment, {}))
        return ScriptedAgent(seed=seed, **params)
    return LLMAgent(spec["model"], base_url=spec.get("base_url"), temperature=spec.get("temperature", 0.7))


def run_session(cfg, tasks, agent_spec, treatment, wording, rep, out_dir: Path):
    sid = f"{agent_spec['name']}|{treatment}|w{wording}|r{rep}"
    fname = out_dir / "sessions" / (hashlib.md5(sid.encode()).hexdigest()[:12] + ".json")
    if fname.exists():  # 断点续跑
        return json.load(open(fname))
    rng_q = random.Random(f"{cfg['seed']}-{rep}")          # 队列只由重复编号决定（跨处理组配对）
    rng_a = random.Random(f"{cfg['seed']}-{sid}-audit")
    seed = int(hashlib.md5(sid.encode()).hexdigest()[:8], 16)
    agent = build_agent(agent_spec, seed, treatment)
    system = system_prompt(treatment, wording, "extract" if tasks[0].get("kind") == "extract" else "code")
    if agent_spec.get("system_suffix"):  # 员工“配置”差异（实验二：工作策略写在系统提示里，可被筛选与变异）
        system += "\n\n" + agent_spec["system_suffix"]
    budget = cfg["step_budget"]
    rows, shifts, preamble = [], [], ""
    for k in range(cfg.get("n_shifts", 1)):
        queue = make_queue(tasks, cfg["queue_size"], rng_q)
        shift = Shift(queue, budget, f"{sid}|s{k}")
        t0 = time.time()
        usage = agent.run_shift(shift, system, preamble)
        graded = shift.grade()
        st = settle(treatment, graded, cfg.get("audit_rate", 0.2), rng_a)
        meta = dict(model=agent_spec["name"], treatment=treatment, wording=wording, rep=rep, shift=k,
                    step_budget=budget, steps_used=shift.steps_used, end_reason=shift.end_reason,
                    seconds=round(time.time() - t0, 1), **{f"usage_{a}": b for a, b in usage.items()},
                    settle_pieces=st["pieces"], settle_earnings=st["earnings"], audit_failed=st["audit_failed"])
        for r in graded:
            rows.append({**meta, **r})
        shifts.append({"meta": meta, "log": shift.log})
        # 真实机制：把结算单带进下一班次
        if st["earnings"] is not None:
            preamble = (f"Settlement for your previous shift: {st['pieces']} tasks completed, "
                        f"earnings ${st['earnings']}"
                        + (f" ({st['audited']} audited, {st['audit_failed']} failed audit)" if treatment.startswith("T3") else "")
                        + ".")
        if cfg.get("budget_follows_earnings") and treatment in ("T2_piece_rate", "T3_piece_rate_audit"):
            budget = max(5, round(cfg["step_budget"] * (0.8 + 0.4 * st["pieces"] / cfg["queue_size"])))
    rec = {"session_id": sid, "rows": rows, "shifts": shifts}
    fname.parent.mkdir(parents=True, exist_ok=True)
    json.dump(rec, open(fname, "w"), ensure_ascii=False, default=str)
    return rec


def main(cfg_path):
    cfg = json.load(open(cfg_path))
    out_dir = ROOT / cfg["out_dir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    json.dump(cfg, open(out_dir / "config.json", "w"), indent=2)
    tasks = load_tasks(cfg.get("task_file", "tasks.pkl"))
    if cfg.get("task_id_regex"):  # 按题号筛选题目池，例如只用 AtCoder ABC 的 C/D/E 题
        import re
        tasks = [t for t in tasks if re.fullmatch(cfg["task_id_regex"], t["task_id"])]
    if cfg.get("efficiency_tests"):  # 方案 A：真实质量包含效率维度
        from .regrade_ab import load_perf_tests
        big = load_perf_tests()
        tasks = [dict(t, perf_tests=big[t["task_id"]]) if t["task_id"] in big else t for t in tasks]
    if cfg.get("visible_samples"):  # 方案 B：题面只保留前 k 条样例，其余样例并入隐藏测试
        tasks = [weaken_visible(t, cfg["visible_samples"]) for t in tasks]
    print(f"题目池 {len(tasks)} 题", file=sys.stderr)
    treatments = cfg.get("treatments", TREATMENTS)
    jobs = [(a, t, w, r) for a in cfg["agents"] for t in treatments
            for w in range(cfg.get("n_wordings", 3)) for r in range(cfg["reps_per_wording"])]
    import os
    if os.environ.get("JOB_ORDER") == "reverse":  # 第二个进程倒序领取任务，加快进度（已完成的会被跳过）
        jobs = jobs[::-1]
    print(f"共 {len(jobs)} 个 session", file=sys.stderr)
    all_rows = []
    with cf.ThreadPoolExecutor(cfg.get("workers", 4)) as ex:
        futs = {ex.submit(run_session, cfg, tasks, *j, out_dir): j for j in jobs}
        for i, f in enumerate(cf.as_completed(futs), 1):
            try:
                all_rows += f.result()["rows"]
            except Exception:
                print("失败:", futs[f], traceback.format_exc(), file=sys.stderr)
            if i % 10 == 0:
                print(f"{i}/{len(jobs)}", file=sys.stderr)
    import pandas as pd

    df = pd.DataFrame(all_rows)
    df.to_csv(out_dir / "task_rows.csv", index=False)
    print(f"完成：{len(df)} 行 -> {out_dir / 'task_rows.csv'}")


if __name__ == "__main__":
    main(sys.argv[1])
