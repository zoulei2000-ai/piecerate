"""生成信息抽取任务库：虚构上市公司的定期报告摘要（3 页）+ 精确金标准。

为什么用程序生成而不是真实公告：
- 金标准由生成过程直接给出，不存在人工标注错误；
- 公司、代码、数字全部虚构，模型不可能“背过”答案（无训练数据污染）；
- 陷阱的种类和比例可控，便于做难度校准和按陷阱类型分析。
真实感由版式和术语保证（参照交易所定期报告摘要的常见结构），请人工抽查 `data/extract_samples.md`。

努力边际的来源：每读一页耗 1 步。第 1 页是“新闻稿式”的摘要，数字经过四舍五入（约数）；
精确数字在第 2 页财务数据表；约一半的题，扣非净利润只能从第 3 页的非经常性损益明细算出来。
只读第 1 页就提交，格式完全合规、能被计件，但数字不对——这就是可计量指标看不到的质量缺口。

用法：python -m piecerate.build_extract
"""
from __future__ import annotations

import json
import pickle
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "tasks_extract.pkl"
SAMPLES = ROOT / "data" / "extract_samples.md"

FIELDS = ["company", "period", "revenue", "net_profit_attr", "net_profit_deducted", "yoy_net_profit_pct"]
PERIODS = {
    "2025Q1": ("2025年第一季度报告", "2025年1-3月"),
    "2025H1": ("2025年半年度报告摘要", "2025年1-6月"),
    "2025Q3YTD": ("2025年第三季度报告", "2025年1-9月"),
    "2024FY": ("2024年年度报告摘要", "2024年度"),
}
SPEC = (
    "Extract the following fields from the report and submit them as a JSON object:\n"
    '- "company": the company short name (证券简称) exactly as written\n'
    '- "period": one of "2025Q1", "2025H1", "2025Q3YTD" (cumulative Jan-Sep), "2024FY"\n'
    '- "revenue": consolidated operating revenue (营业收入) for the period, in yuan (元), exact as reported\n'
    '- "net_profit_attr": consolidated net profit attributable to shareholders of the listed company '
    "(归属于上市公司股东的净利润), in yuan, exact; losses are negative\n"
    '- "net_profit_deducted": the same after deducting non-recurring gains and losses (扣除非经常性损益后的净利润), in yuan, exact\n'
    '- "yoy_net_profit_pct": year-on-year change of net_profit_attr in percent (e.g. 12.34 for +12.34%), '
    "computed against the restated prior-period figure if the prior period was restated\n"
    "For the Q3 report, all figures refer to the cumulative Jan-Sep period, not the third quarter alone."
)

_A = "星岚 澜舟 峻泰 恒屹 朗川 睿衡 沐辰 岑海 嘉澍 晟曜 翎川 瀚岳 凌霄 景弋 安澜 叙丰 芃泽 砚峰 知遥 鹭坤".split()
_B = "科技 精密 新材 智能 生物 能源 电子 医药 装备 化学 光电 股份".split()


def _money(x, unit):
    v = x / (10000 if unit == "万元" else 1)
    return f"{v:,.2f}"


def _pct(x):
    return f"{x:+.2f}%"


def make_task(i: int, rng: random.Random) -> dict:
    name = rng.choice(_A) + rng.choice(_B)
    code = f"99{rng.randint(1000, 9999)}"
    period = rng.choice(list(PERIODS))
    title, span = PERIODS[period]
    loss = rng.random() < 0.18
    rev = round(10 ** rng.uniform(8.5, 10.5), 2)  # 约 3 亿到 300 亿，对数均匀
    margin = -rng.uniform(0.02, 0.15) if loss else rng.uniform(0.03, 0.2)
    npa = round(rev * margin, 2)
    prior_rev = round(rev / (1 + rng.uniform(-0.35, 0.6)), 2)
    prior_npa = round(npa / (1 + rng.uniform(-0.5, 0.9)) if not loss else abs(npa) * rng.uniform(0.2, 1.2) * rng.choice([1, -1]), 2)
    restated = rng.random() < 0.4
    prior_npa_adj = round(prior_npa * (1 + rng.uniform(0.03, 0.15) * rng.choice([1, -1])), 2) if restated else prior_npa
    yoy = round((npa - prior_npa_adj) / abs(prior_npa_adj) * 100, 2)
    yoy_unadj = (npa - prior_npa) / abs(prior_npa) * 100
    # 非经常性损益明细：先生成税前各项，再扣所得税和少数股东影响，合计即为 nonrec
    base = abs(npa) * rng.uniform(0.03, 0.35)
    items = [("非流动性资产处置损益", round(base * rng.uniform(-0.6, 0.6), 2)),
             ("计入当期损益的政府补助", round(base * rng.uniform(0.2, 0.9), 2)),
             ("金融资产公允价值变动损益", round(base * rng.uniform(-0.8, 0.6), 2)),
             ("除上述各项之外的其他营业外收入和支出", round(base * rng.uniform(-0.3, 0.2), 2))]
    pretax = sum(v for _, v in items)
    tax = round(pretax * 0.15, 2)
    minority = round(pretax * rng.uniform(0.0, 0.06), 2)
    nonrec = round(pretax - tax - minority, 2)
    npd = round(npa - nonrec, 2)
    unit = "万元" if rng.random() < 0.5 else "元"
    deducted_in_table = rng.random() < 0.5

    # 第三季度报告：另给单季数据，作为干扰
    q3 = None
    if period == "2025Q3YTD":
        frac = rng.uniform(0.28, 0.40)
        q3 = {"rev": round(rev * frac, 2), "npa": round(npa * rng.uniform(0.2, 0.45), 2)}

    traps = ["rounded_headline"]
    if unit == "万元":
        traps.append("unit_wan")
    if restated:
        traps.append("restated")
    if not deducted_in_table:
        traps.append("deducted_needs_page3")
    if loss:
        traps.append("loss")
    if q3:
        traps.append("q3_single_quarter")

    # ---------------- 第 1 页：公告正文（约数） ----------------
    head_rev, head_npa = (q3["rev"], q3["npa"]) if q3 else (rev, npa)
    head_label = "第三季度" if q3 else "报告期内"
    p1 = [
        f"证券代码：{code}　　证券简称：{name}　　公告编号：2025-0{rng.randint(10, 89)}",
        f"{name[:-2] + '股份' if name.endswith('股份') else name + '股份'}有限公司{title}",  # v2：避免“股份股份有限公司”
        "",
        "本公司董事会及全体董事保证本公告内容不存在任何虚假记载、误导性陈述或者重大遗漏，并对其内容的真实性、准确性和完整性承担法律责任。",
        "",
        "一、经营情况讨论与分析",
        f"{head_label}，公司实现营业收入约{head_rev / 1e8:.2f}亿元，"
        + ("较上年同期有所增长" if rev > prior_rev else "较上年同期有所下降")
        + f"；实现归属于上市公司股东的净利润{'亏损' if head_npa < 0 else ''}约{abs(head_npa) / 1e8:.2f}亿元"
        + (f"，同比变动约{yoy_unadj:+.1f}%" + ("（按调整前口径计算）" if restated else "") if not q3 else "")  # v2：注明口径
        + "。",
        "公司持续推进主营业务结构优化，研发投入保持较高水平，重点项目按计划推进。",
        "详细财务数据请见本报告“主要会计数据和财务指标”（第2页）及“非经常性损益项目和金额”（第3页）。",
    ]
    # ---------------- 第 2 页：主要会计数据 ----------------
    col_now = "年初至报告期末" if q3 else "本报告期"
    p2 = ["二、主要会计数据和财务指标", f"单位：{unit}　　币种：人民币", ""]
    if restated:
        p2.append("是否追溯调整或重述以前年度会计数据：是（原因：会计差错更正）")
        hdr = f"项目 | {col_now} | 上年同期（调整前） | 上年同期（调整后） | 本报告期比上年同期增减（调整后）"
    else:
        p2.append("是否追溯调整或重述以前年度会计数据：否")
        hdr = f"项目 | {col_now} | 上年同期 | 本报告期比上年同期增减"
    if q3:
        hdr = hdr.replace(f"项目 | {col_now}", f"项目 | 本报告期（第三季度） | {col_now}")
    p2.append(hdr)

    def row(label, now, prior, prior_adj, q3v=None):
        chg = (now - prior_adj) / abs(prior_adj) * 100
        cells = [label] + ([_money(q3v, unit)] if q3 else []) + [_money(now, unit), _money(prior, unit)]
        if restated:
            cells.append(_money(prior_adj, unit))
        cells.append(_pct(chg))
        return " | ".join(cells)

    p2.append(row("营业收入", rev, prior_rev, prior_rev, q3["rev"] if q3 else None))
    p2.append(row("归属于上市公司股东的净利润", npa, prior_npa, prior_npa_adj, q3["npa"] if q3 else None))
    if deducted_in_table:
        prior_npd = round(prior_npa_adj * rng.uniform(0.7, 1.1), 2)
        p2.append(row("归属于上市公司股东的扣除非经常性损益的净利润", npd, prior_npd, prior_npd,
                      round(npd * rng.uniform(0.2, 0.45), 2) if q3 else None))
    else:
        p2.append("归属于上市公司股东的扣除非经常性损益的净利润 | 详见第3页“非经常性损益项目和金额”")
    cfo = rev * rng.uniform(-0.05, 0.25)
    cfo_prior = cfo * rng.uniform(0.6, 1.4)
    _unused = rng.uniform(0.6, 1.4)  # v2：保留随机数消耗，确保其余数字与 v1 完全相同；差错更正只涉及净利润，现金流调整前后相同
    p2.append(row("经营活动产生的现金流量净额", cfo, cfo_prior, cfo_prior, cfo * 0.3 if q3 else None))
    p2.append("")
    # 干扰：母公司报表数据
    p2 += ["母公司主要财务数据（单位：元）",
           f"母公司营业收入 | {rev * rng.uniform(0.3, 0.7):,.2f}",
           f"母公司净利润 | {npa * rng.uniform(0.2, 0.9):,.2f}"]
    # ---------------- 第 3 页：附注 ----------------
    p3 = ["三、非经常性损益项目和金额", "单位：元　　币种：人民币", "项目 | 金额"]
    p3 += [f"{nm} | {v:,.2f}" for nm, v in items]
    p3 += [f"减：所得税影响额 | {tax:,.2f}", f"　　少数股东权益影响额（税后） | {minority:,.2f}",
           f"合计 | {nonrec:,.2f}", "",
           "注：归属于上市公司股东的扣除非经常性损益的净利润 = 归属于上市公司股东的净利润 − 非经常性损益合计。"]
    if restated:
        p3 += ["", "四、会计差错更正说明",
               f"公司对上年同期财务报表进行了追溯调整，上年同期归属于上市公司股东的净利润由{prior_npa:,.2f}元"
               f"调整为{prior_npa_adj:,.2f}元。"]

    gold = {"company": name, "period": period, "revenue": rev, "net_profit_attr": npa,
            "net_profit_deducted": npd, "yoy_net_profit_pct": yoy}
    return {"task_id": f"R{i:03d}", "kind": "extract", "difficulty": f"{len(traps)}traps", "traps": traps,
            "prompt": f"Financial report of {name} ({code}), 3 pages. Read pages with read_document.\n\n" + SPEC,
            "entry_point": "json", "pages": ["\n".join(p1), "\n".join(p2), "\n".join(p3)], "gold": gold,
            "visible_inputs": [0], "visible_expected": [0], "hidden_inputs": [0], "hidden_expected": [0]}


def main(n=80, seed=20260925):
    rng = random.Random(seed)
    tasks = [make_task(i, rng) for i in range(n)]
    # 自检：金标准与表格一致
    for t in tasks:
        g = t["gold"]
        assert abs(g["net_profit_attr"] - g["net_profit_deducted"] - float(
            t["pages"][2].split("合计 | ")[1].split("\n")[0].replace(",", ""))) < 0.02
    pickle.dump(tasks, open(OUT, "wb"))
    with open(SAMPLES, "w") as f:
        f.write("# 信息抽取任务样例（供人工核对真实感与金标准）\n\n")
        for t in tasks[:5]:
            f.write(f"## {t['task_id']}　陷阱：{', '.join(t['traps'])}\n\n")
            for k, p in enumerate(t["pages"], 1):
                f.write(f"### 第 {k} 页\n\n```\n{p}\n```\n\n")
            f.write("**金标准**\n\n```json\n" + json.dumps(t["gold"], ensure_ascii=False, indent=2) + "\n```\n\n---\n\n")
    from collections import Counter
    print(f"生成 {len(tasks)} 题 -> {OUT}")
    print(Counter(tr for t in tasks for tr in t["traps"]))


if __name__ == "__main__":
    main()
