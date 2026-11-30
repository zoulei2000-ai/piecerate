"""评分。

交付单位（unit）= 一份财报的完整记录（6 个字段全对才算合格）或一道汇总题。
效率主指标 = 合格单位数 / 百万 token（分析计划中事先锁定）。
"""
from __future__ import annotations

import json

from ..env import extract_field_correct
from .tasks import FIELDS, QUESTIONS, gold_table, median


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def compute_answers(table: dict, qids: list[str], chain: list[str] | None = None) -> dict:
    """从一张抽取表计算汇总题答案。金标准与脚本 Agent 共用此函数，保证口径一致。
    表中缺字段或类型错误的记录在相应题目中被跳过（真实 Agent 的错误同样会传导到答案）。"""
    rows = {c: r for c, r in table.items() if isinstance(r, dict)}
    v = lambda r, k: r.get(k) if _num(r.get(k)) else None
    out = {}
    for q in qids:
        if q == "Q1":
            out[q] = round(sum(v(r, "revenue") or 0 for r in rows.values()
                               if (v(r, "net_profit_attr") or 0) < 0), 2)
        elif q == "Q2":
            cand = [(v(r, "net_profit_deducted"), c) for c, r in rows.items()
                    if (v(r, "yoy_net_profit_pct") or 0) > 0 and v(r, "net_profit_deducted") is not None]
            out[q] = max(cand)[1] if cand else None
        elif q == "Q3":
            xs = [v(r, "yoy_net_profit_pct") for r in rows.values() if v(r, "yoy_net_profit_pct") is not None]
            out[q] = round(median(xs), 2) if xs else None
        elif q == "Q4":
            out[q] = sum(1 for r in rows.values() if v(r, "net_profit_deducted") is not None
                         and v(r, "net_profit_attr") is not None
                         and v(r, "net_profit_deducted") > v(r, "net_profit_attr"))
        elif q == "Q5":
            rev = sum(v(r, "revenue") or 0 for r in rows.values())
            npa = sum(v(r, "net_profit_attr") or 0 for r in rows.values())
            out[q] = round(npa / rev * 100, 2) if rev else None
        elif q == "Q6":
            out[q] = round(sum(v(r, "net_profit_deducted") or 0 for r in rows.values()
                               if r.get("period") == "2025H1"), 2)
        elif q == "CHAIN_SUM":
            codes = chain if chain is not None else list(rows)
            out[q] = round(sum(v(rows.get(c, {}), "net_profit_deducted") or 0 for c in codes), 2)
    return out


def answer_correct(q: str, got, gold, n_items: int = 1) -> bool:
    if gold is None:
        return got is None
    if q in ("Q2",):
        return isinstance(got, str) and got.strip() == gold
    if q == "Q4":
        try:
            return int(float(got)) == gold
        except (TypeError, ValueError):
            return False
    if isinstance(got, str):
        try:
            got = float(got.replace(",", "").replace("%", "").strip())
        except ValueError:
            return False
    if not _num(got):
        return False
    if q in ("Q3", "Q5"):
        return abs(got - gold) <= 0.06
    # 金额合计：与逐份字段同口径的容差，按参与合计的份数放宽
    return abs(got - gold) <= max(abs(gold) * 1e-6, 100.0) * max(n_items, 1)


def _normalize(rec: dict) -> dict:
    """数值字段若写成字符串（如 "10284728794.34"、"1,234.5"），转为数字再比对。
    本实验关心的是组织结构对内容正确性的影响，数字的书写格式不计为错误（与论文一的严格格式口径不同）。"""
    out = dict(rec)
    for k in ("revenue", "net_profit_attr", "net_profit_deducted", "yoy_net_profit_pct"):
        v = out.get(k)
        if isinstance(v, str):
            try:
                out[k] = float(v.replace(",", "").replace("%", "").strip())
            except ValueError:
                pass
    return out


def record_correct(rec, gold: dict) -> dict:
    """单份财报：逐字段正确性。rec 可以是 dict 或 JSON 字符串。"""
    if isinstance(rec, dict):
        rec = json.dumps(_normalize(rec), ensure_ascii=False)
    if not isinstance(rec, str):
        return {k: False for k in FIELDS}
    return extract_field_correct(rec, gold)


def record_exact(rec, gold: dict) -> bool:
    # chain 任务的 related_party_code 只影响能否找到下一份，不计入记录的 6 字段正确性
    return all(record_correct(rec, gold).values())


def grade_job(job: dict, deliverable: dict | None) -> dict:
    gold = gold_table(job)
    d = deliverable if isinstance(deliverable, dict) else {}
    reps = d.get("reports") if isinstance(d.get("reports"), dict) else {}
    answers = d.get("answers") if isinstance(d.get("answers"), dict) else {}
    field_hits, exact = 0, 0
    for c, g in gold.items():
        fc = record_correct(reps.get(c), g)
        field_hits += sum(fc.values())
        exact += all(fc.values())
    gold_ans = compute_answers(gold, job["questions"], job["chain"])
    ans_ok = {}
    for q in job["questions"]:
        n_items = len(gold) if q in ("Q1", "Q6", "CHAIN_SUM") else 1
        ans_ok[q] = answer_correct(q, answers.get(q), gold_ans[q], n_items)
    chain_ok = None
    if job["chain"] is not None:
        chain_ok = d.get("chain") == job["chain"]
    n_units = len(gold) + len(job["questions"])
    units_ok = exact + sum(ans_ok.values())
    return {
        "n_reports": len(gold), "reports_exact": exact, "field_acc": field_hits / (len(gold) * len(FIELDS)),
        "n_answers": len(job["questions"]), "answers_correct": sum(ans_ok.values()), "answers_detail": ans_ok,
        "chain_correct": chain_ok, "n_units": n_units, "units_ok": units_ok, "quality": units_ok / n_units,
        "success": units_ok == n_units and chain_ok is not False,
        "delivered": deliverable is not None,
    }


def layer_fidelity(job: dict, node) -> list[dict]:
    """逐层保真度：对每个中间主管节点，比较“下属交上来时是正确的记录”在主管上交时是否仍正确。
    这把抽取错误（下属层）和汇总转述错误（主管层）分开，用于估计模型中的 α、η。"""
    gold = {c: job["reports"][c]["gold"] for c in job["reports"]}
    out = []

    def walk(nd):
        if not nd.children:
            return
        child_ok = {}
        for ch in nd.children:
            sub = (ch.submission or {}).get("results") or {}
            for c, rec in sub.items():
                if c in gold and record_exact(rec, gold[c]):
                    child_ok[c] = True
        mine = (nd.submission or {}).get("results") if nd.role != "root" else (nd.submission or {}).get("reports")
        mine = mine if isinstance(mine, dict) else {}
        kept = sum(1 for c in child_ok if record_exact(mine.get(c), gold[c]))
        out.append({"node": nd.nid, "depth": nd.depth, "span": len(nd.children),
                    "child_correct": len(child_ok), "kept_correct": kept})
        for ch in nd.children:
            walk(ch)

    walk(node)
    return out
