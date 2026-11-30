"""工作（job）生成。一项工作 = 若干份虚构财报 + 一份交付物要求。

三类工作对应理论模型中的可分解性 φ：
- parallel（φ≈1）：抽取 K 份财报的 6 个字段，各份之间互不依赖。
- mixed（φ 居中）：在 parallel 的基础上，再回答 q 道跨公司汇总题。汇总题依赖全部抽取结果，
  只能在最后由一个人（主管）完成，对应模型中不可拆分的部分 b。q 越大，b 越大。
- chain（φ≈0，强耦合）：财报池中有一条关联方链，从起点公司出发，每份财报第 3 页写明下一家公司。
  要知道该读哪一份，必须先读完上一份，所以天然是串行的；把整个池子分给下属全部读一遍虽然可以并行，
  但代价是读大量无关财报。交付链条顺序和链上扣非净利润之和。

所有数字和公司均为程序生成，金标准由生成过程直接给出（与论文一相同）。
同一个 (family_spec, rep) 生成同一项工作，因此不同组织结构面对完全相同的任务（配对设计）。
"""
from __future__ import annotations

import hashlib
import json
import random
import statistics

from ..build_extract import SPEC, make_task

FIELDS = ["company", "period", "revenue", "net_profit_attr", "net_profit_deducted", "yoy_net_profit_pct"]

# 汇总题：(题号, 中文说明, 英文题面)。答案由 grading.compute_answers 从抽取表计算，金标准用同一函数作用于金标准表。
QUESTIONS = [
    ("Q1", "亏损公司营业收入合计",
     "Sum of revenue (yuan) over all companies whose net_profit_attr is negative (0 if none)."),
    ("Q2", "同比为正的公司中扣非净利润最高者",
     "Among companies with yoy_net_profit_pct > 0, the report code of the one with the highest "
     "net_profit_deducted (null if none)."),
    ("Q3", "同比增速中位数",
     "Median of yoy_net_profit_pct across all companies (percent, 2 decimals)."),
    ("Q4", "扣非净利润高于归母净利润的公司数",
     "Number of companies whose net_profit_deducted is greater than net_profit_attr."),
    ("Q5", "收入加权平均净利率",
     "Revenue-weighted average net margin: sum(net_profit_attr) / sum(revenue) * 100 (percent, 2 decimals)."),
    ("Q6", "半年报公司扣非净利润合计",
     "Sum of net_profit_deducted (yuan) over companies whose period is 2025H1 (0 if none)."),
]


def _seed(*parts) -> int:
    return int(hashlib.md5(json.dumps(parts, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:8], 16)


def _code(t: dict) -> str:
    return t["pages"][0].split("证券代码：")[1].split("　")[0]


def _reports(n: int, rng: random.Random) -> list[dict]:
    """生成 n 份证券代码和简称都互不重复的财报。"""
    out, codes, names = [], set(), set()
    i = 0
    while len(out) < n:
        t = make_task(i, rng)
        i += 1
        c, nm = _code(t), t["gold"]["company"]
        if c in codes or nm in names:
            continue
        codes.add(c)
        names.add(nm)
        t = dict(t, code=c)
        out.append(t)
    return out


def _link(t: dict, nxt: dict | None) -> dict:
    """在第 3 页末尾加一节“重大关联交易”，指向下一家公司。"""
    pages = list(t["pages"])
    if nxt is None:
        sec = "五、重大关联交易\n报告期内，公司未发生重大关联交易。"
    else:
        sec = (f"五、重大关联交易\n报告期内，公司最大的关联交易对手为{nxt['gold']['company']}"
               f"（证券代码：{nxt['code']}），交易内容为日常采购与销售，定价公允。")
    pages[2] = pages[2] + "\n\n" + sec
    gold = dict(t["gold"], related_party_code=nxt["code"] if nxt else None)
    return dict(t, pages=pages, gold=gold)


def make_job(spec: dict, rep: int) -> dict:
    """spec 例：{"family": "parallel", "K": 16}、{"family": "mixed", "K": 16, "q": 4}、
    {"family": "chain", "pool": 40, "length": 6}。"""
    fam = spec["family"]
    rng = random.Random(_seed(spec, rep))
    if fam in ("parallel", "mixed"):
        reps = _reports(spec["K"], rng)
        qs = QUESTIONS[: spec.get("q", 0)] if fam == "mixed" else []
        job = {"family": fam, "reports": {t["code"]: t for t in reps}, "targets": [t["code"] for t in reps],
               "questions": [q[0] for q in qs], "start": None, "chain": None}
    elif fam == "chain":
        pool = _reports(spec["pool"], rng)
        chain = pool[: spec["length"]]
        rest = pool[spec["length"]:]
        linked = {}
        for i, t in enumerate(chain):
            linked[t["code"]] = _link(t, chain[i + 1] if i + 1 < len(chain) else None)
        for t in rest:  # 干扰项也有关联方，指向池中其他非链公司，避免“有关联方”本身泄露答案
            other = rng.choice([u for u in rest if u is not t] or [None])
            linked[t["code"]] = _link(t, other if rng.random() < 0.7 else None)
        codes = list(linked)
        rng.shuffle(codes)
        job = {"family": fam, "reports": {c: linked[c] for c in codes}, "targets": [t["code"] for t in chain],
               "questions": ["CHAIN_SUM"], "start": chain[0]["code"], "chain": [t["code"] for t in chain]}
    else:
        raise ValueError(fam)
    job["spec"], job["rep"] = spec, rep
    job["job_id"] = f"{fam}-" + hashlib.md5(json.dumps([spec, rep]).encode()).hexdigest()[:8]
    return job


# ---------------------------------------------------------------- 题面文字

FIELD_SPEC = SPEC.replace("from the report and submit them as a JSON object",
                          "from each report")


def job_brief(job: dict) -> str:
    """根节点（或单 Agent）看到的完整工作说明。"""
    fam = job["family"]
    lines = []
    if fam in ("parallel", "mixed"):
        lines.append(f"Job: extract key figures from {len(job['targets'])} financial reports (3 pages each).")
        lines.append("Report codes: " + ", ".join(job["targets"]))
    else:
        lines.append(f"Job: a pool of {len(job['reports'])} financial reports (3 pages each) is available. "
                     f"Starting from report {job['start']}, follow the chain of related parties: page 3 of each "
                     "report, section 五、重大关联交易, names the largest related-party counterparty and its code. "
                     "Follow the chain until a report states that there was no major related-party transaction.")
        lines.append("All report codes in the pool: " + ", ".join(job["reports"]))
    lines.append("\n" + FIELD_SPEC)
    if fam == "chain":
        lines.append('Also include "related_party_code": the code named in section 五 (null if none).')
    if job["questions"] and fam == "mixed":
        lines.append("\nAfter extraction, answer these questions using your extracted figures:")
        for q in QUESTIONS:
            if q[0] in job["questions"]:
                lines.append(f"- {q[0]}: {q[2]}")
    if fam == "chain":
        lines.append("\nAnswer CHAIN_SUM: the sum of net_profit_deducted (yuan) over all reports on the chain, "
                     "including the starting report.")
    lines.append("\nDeliverable (call submit_final once): a JSON object with "
                 '"reports" = {report_code: {fields}} for ' + ("every chain report" if fam == "chain"
                                                               else "every report code above")
                 + (', "chain" = ordered list of chain report codes starting with ' + job["start"]
                    if fam == "chain" else "")
                 + (', "answers" = {question_id: value}' if job["questions"] else "") + ".")
    return "\n".join(lines)


def assignment_brief(job: dict, codes: list[str], instructions: str) -> str:
    """下属收到的任务说明：只含被分配的财报和字段要求，不含整项工作的汇总题。"""
    s = [f"Your manager assigned you {len(codes)} report(s): " + ", ".join(codes),
         "Read pages with read_document and extract, for each assigned report:\n" + FIELD_SPEC]
    if job["family"] == "chain":
        s.append('Also include "related_party_code": the code named on page 3 section 五 (null if none).')
    if instructions:
        s.append("Instructions from your manager: " + instructions)
    s.append('When done, call submit with "results" = {report_code: {fields}} for every assigned report.')
    return "\n\n".join(s)


def gold_table(job: dict) -> dict:
    return {c: job["reports"][c]["gold"] for c in job["targets"]}


def median(xs):
    return statistics.median(xs) if xs else None
