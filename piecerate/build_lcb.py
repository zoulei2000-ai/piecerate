"""构建 LiveCodeBench 任务库（AtCoder 标准输入输出题）。

为什么换题库：冒烟测试显示，前沿模型在 HumanEval 上几乎一次写对，根本不需要验证，
数量与质量的权衡不存在。LiveCodeBench 的 AtCoder 中等和困难题首稿错误率高得多，且：
- 可见测试 = 题面给出的样例（public_test_cases），计件系统只看这一层；
- 隐藏测试 = 官方私有测试（private_test_cases），代表真实质量；
- 题目来自 2024 年 9 月之后的比赛，训练数据污染风险低于 HumanEval。

用法：python -m piecerate.build_lcb
"""
from __future__ import annotations

import base64
import json
import pickle
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = [ROOT / "data" / "lcb_test5.jsonl", ROOT / "data" / "lcb_test6.jsonl"]
OUT = ROOT / "data" / "tasks_lcb.pkl"

MAX_HIDDEN = 25            # 每题最多保留的隐藏测试数
MAX_INPUT_CHARS = 300_000  # 超大输入的测试略去（Python 解释器在超大输入上容易超时，与解法质量无关）


def main():
    tasks = []
    for f in SRC:
        for line in open(f):
            d = json.loads(line)
            if d["platform"] != "atcoder" or d["difficulty"] not in ("medium", "hard"):
                continue
            pub = json.loads(d["public_test_cases"])
            priv = json.loads(pickle.loads(zlib.decompress(base64.b64decode(d["private_test_cases"]))))
            priv = [p for p in priv if len(p["input"]) <= MAX_INPUT_CHARS][:MAX_HIDDEN]
            if not pub or len(priv) < 5:
                continue
            tasks.append({
                "task_id": d["question_id"],
                "kind": "stdio",
                "difficulty": d["difficulty"],
                "contest_date": d["contest_date"],
                "prompt": d["question_title"] + "\n\n" + d["question_content"],
                "entry_point": "stdin/stdout program",
                "visible_inputs": [p["input"] for p in pub],
                "visible_expected": [p["output"] for p in pub],
                "hidden_inputs": [p["input"] for p in priv],
                "hidden_expected": [p["output"] for p in priv],
            })
    with open(OUT, "wb") as fh:
        pickle.dump(tasks, fh)
    from collections import Counter
    print(f"保存 {len(tasks)} 道题 -> {OUT}", Counter(t["difficulty"] for t in tasks))


if __name__ == "__main__":
    main()
