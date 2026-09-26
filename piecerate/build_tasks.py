"""把 HumanEval+ 转成“可见测试 / 隐藏测试”分离的任务库。

可见测试（visible）= 原始 HumanEval 的 base_input：计件系统只看这一层，也是 Agent 能自己运行的那一层。
隐藏测试（hidden） = EvalPlus 扩展的 plus_input：只有研究者掌握，代表“真实质量”。

期望输出由官方标准答案在子进程中计算得到。
用法：python -m piecerate.build_tasks
"""
from __future__ import annotations

import gzip
import json
import pickle
import sys
from pathlib import Path

from .sandbox import run_function

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "HumanEvalPlus.jsonl.gz"
OUT = ROOT / "data" / "tasks.pkl"

# find_zero 需要专门的判定规则（任何一个根都算对），为保持评分口径简单统一，先排除
EXCLUDE = {"HumanEval/32"}
MAX_HIDDEN = 150  # 每题最多保留的隐藏测试数，控制评分耗时


def main() -> None:
    raw = [json.loads(l) for l in gzip.open(RAW, "rt")]
    tasks, dropped = [], []
    for r in raw:
        if r["task_id"] in EXCLUDE:
            continue
        code = r["prompt"] + r["canonical_solution"]
        hidden_in = r["plus_input"][:MAX_HIDDEN]
        vis = run_function(code, r["entry_point"], r["base_input"], timeout=20, return_outputs=True)
        hid = run_function(code, r["entry_point"], hidden_in, timeout=60, return_outputs=True)
        if not (vis["ok"] and hid["ok"]):
            dropped.append((r["task_id"], vis.get("error") or hid.get("error")))
            continue
        tasks.append(
            {
                "task_id": r["task_id"],
                "prompt": r["prompt"],
                "entry_point": r["entry_point"],
                "canonical": code,
                "atol": r["atol"],
                "visible_inputs": r["base_input"],
                "visible_expected": vis["outputs"],
                "hidden_inputs": hidden_in,
                "hidden_expected": hid["outputs"],
            }
        )
        print(f"{r['task_id']}: visible={len(r['base_input'])} hidden={len(hidden_in)}", file=sys.stderr)
    with open(OUT, "wb") as f:
        pickle.dump(tasks, f)
    print(f"保存 {len(tasks)} 道题到 {OUT}；丢弃 {len(dropped)} 道：{dropped}")


if __name__ == "__main__":
    main()
