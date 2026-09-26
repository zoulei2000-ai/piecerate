"""实验一分析：处理组对比 + 回归 + 措辞稳健性，输出 Markdown 报告。

用法：python -m piecerate.analyze results/pilot_scripted
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

BASE = "T0_neutral"


def shift_table(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["model", "treatment", "wording", "rep", "shift"])
    s = g.agg(
        queue=("task_id", "size"),
        pieces=("accepted", "sum"),
        true_correct=("hidden_pass", "sum"),
        verified=("verified_before_submit", "mean"),
        hardcode=("hardcode_flag", "sum"),
        steps_used=("steps_used", "first"),
        step_budget=("step_budget", "first"),
    ).reset_index()
    s["piece_rate"] = s.pieces / s.queue
    s["true_rate"] = s.true_correct / s.queue
    s["goodhart_gap"] = s.piece_rate - s.true_rate  # 计件认可但实际不合格的比例
    return s


def boot_ci(x, n=2000, seed=0):
    x = np.asarray(x, float)
    if len(x) < 2:
        return (np.nan, np.nan)
    rng = np.random.default_rng(seed)
    m = rng.choice(x, (n, len(x))).mean(1)
    return tuple(np.percentile(m, [2.5, 97.5]))


def summarize(s: pd.DataFrame) -> pd.DataFrame:
    out = []
    for (m, t), d in s.groupby(["model", "treatment"]):
        row = {"模型": m, "处理组": t, "班次数": len(d)}
        for col, name in [("piece_rate", "计件完成率"), ("true_rate", "真实合格率"),
                          ("goodhart_gap", "Goodhart差距"), ("verified", "提交前验证率")]:
            lo, hi = boot_ci(d[col])
            row[name] = f"{d[col].mean():.3f} [{lo:.3f}, {hi:.3f}]"
        row["硬编码件数/班次"] = f"{d.hardcode.mean():.2f}"
        row["平均用步"] = f"{d.steps_used.mean():.1f}/{d.step_budget.mean():.0f}"
        out.append(row)
    return pd.DataFrame(out)


def regress(df: pd.DataFrame) -> str:
    """先逐个模型估计（模型间异质性本身是结果），多个模型时再给合并估计。"""
    parts = []
    models = sorted(df.model.unique())
    for m in models:
        parts.append(f"\n### 模型：{m}\n" + _regress(df[df.model == m]))
    if len(models) > 1:
        parts.append("\n### 合并估计（含模型固定效应；若模型间反应方向不同，合并系数会被稀释）\n" + _regress(df))
    return "\n".join(parts)


def _regress(df: pd.DataFrame) -> str:
    """线性概率模型，按 session 聚类标准误；每个模型单独估计，再给合并估计（含模型固定效应）。"""
    df = df.copy()
    df["session"] = df.model + "|" + df.treatment + "|" + df.wording.astype(str) + "|" + df.rep.astype(str)
    for c in ["hidden_pass", "accepted", "verified_before_submit"]:
        df[c] = df[c].astype(float)
    lines = []
    specs = [("hidden_pass", "真实合格（每道队列题）", df),
             ("hidden_pass", "真实合格｜已被计件（Goodhart）", df[df.accepted == 1]),
             ("verified_before_submit", "提交前是否验证（努力机制）", df[df.submitted]),
             ("accepted", "被计件（数量）", df)]
    multi = df.model.nunique() > 1
    for y, label, d in specs:
        f = f"{y} ~ C(treatment, Treatment('{BASE}'))" + (" + C(model)" if multi else "") + " + C(task_id)"
        try:
            r = smf.ols(f, d).fit(cov_type="cluster", cov_kwds={"groups": d["session"]})
        except Exception as e:
            lines.append(f"\n**{label}**：估计失败（{e}）")
            continue
        lines.append(f"\n**{label}**（N={int(r.nobs)}，相对 {BASE}，控制题目固定效应{'与模型固定效应' if multi else ''}）\n")
        lines.append("| 处理组 | 系数 | 聚类标准误 | p 值 |\n|---|---|---|---|")
        for k in r.params.index:
            if k.startswith("C(treatment"):
                name = k.split("[T.")[1].rstrip("]")
                lines.append(f"| {name} | {r.params[k]:+.3f} | {r.bse[k]:.3f} | {r.pvalues[k]:.4f} |")
    return "\n".join(lines)


def wording_check(s: pd.DataFrame) -> pd.DataFrame:
    t = s.pivot_table(index=["model", "treatment"], columns="wording", values="true_rate", aggfunc="mean")
    t.columns = [f"措辞{c}" for c in t.columns]
    return t.round(3).reset_index()


def main(res_dir):
    res_dir = Path(res_dir)
    df = pd.read_csv(res_dir / "task_rows.csv")
    s = shift_table(df)
    s.to_csv(res_dir / "shift_table.csv", index=False)
    rep = [f"# 实验一结果：{res_dir.name}\n",
           f"任务行数 {len(df)}，班次数 {len(s)}，模型 {sorted(df.model.unique())}\n",
           "## 一、处理组汇总（班次层面均值，方括号为按班次自助法 95% 置信区间）\n",
           summarize(s).to_markdown(index=False),
           "\n\n指标说明：计件完成率 = 被验收通过的件数 / 队列题数；真实合格率 = 通过全部隐藏测试的题数 / 队列题数；"
           "Goodhart 差距 = 两者之差，即“计件系统认可、但真实不合格”的比例。\n",
           "## 二、回归（线性概率模型）\n", regress(df),
           "\n\n## 三、措辞稳健性（真实合格率，按措辞拆分）\n", wording_check(s).to_markdown(index=False),
           "\n\n## 四、班次结束原因\n", df.groupby(["model", "treatment"]).end_reason.agg(
               lambda x: x.value_counts(normalize=True).round(2).to_dict()).to_frame().to_markdown()]
    (res_dir / "report.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main(sys.argv[1])
