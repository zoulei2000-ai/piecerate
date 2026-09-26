"""实验一正式分析（按运行前锁定的分析计划）。

主要结局（班次层面）：自我检查次数 = 运行验收测试次数 + 自编脚本次数；是否提前收工（预算未用完即结束）
注：事后发现“提前收工”的班次 96% 是在全部任务都已提交之后结束的，因此它更接近“做完即收工”，报告中据此解读。
次要结局：已计件中不合格比例、按队列真实合格率、计件完成率
检验：OLS，处理组虚拟变量（基准 T0），控制模型固定效应，HC1 稳健标准误；另分模型估计；
主要结局的 3 个关键对比（T2−T0、T3−T0、T3−T5）做 Holm 校正。

用法：python -m piecerate.analyze_exp1 results/exp1_main
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests

SURF, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e0"
TCOL = {"T0_neutral": "#2a78d6", "T2_piece_rate": "#eb6834", "T3_piece_rate_audit": "#1baf7a", "T5_audit_only": "#eda100"}
TLAB = {"T0_neutral": "中性", "T2_piece_rate": "计件", "T3_piece_rate_audit": "计件+抽检扣钱", "T5_audit_only": "只抽检不扣钱"}
for _f in ["Noto Sans CJK SC", "Noto Sans CJK HK", "Noto Serif CJK SC", "WenQuanYi Zen Hei"]:
    try:
        matplotlib.font_manager.findfont(_f, fallback_to_default=False)
        plt.rcParams["font.family"] = _f
        break
    except Exception:
        continue


def shifts(d):
    for c in ["accepted", "hidden_pass", "submitted"]:
        d[c] = d[c].fillna(False).astype(bool)
    s = d.groupby(["model", "treatment", "wording", "rep"]).agg(
        q=("task_id", "size"), acc=("accepted", "sum"), ok=("hidden_pass", "sum"),
        runs=("n_accept_runs", "sum"), scr=("n_script_runs", "sum"), steps=("steps_used", "first"),
        budget=("step_budget", "first"), end=("end_reason", "first")).reset_index()
    s["checks"] = s.runs + s.scr
    s["early"] = (s.end == "agent_ended").astype(float)
    s["acc_rate"], s["true_rate"] = s.acc / s.q, s.ok / s.q
    s["bad"] = s.acc - s.ok
    return s


def ols(s, y, formula_rhs):
    return smf.ols(f"{y} ~ {formula_rhs}", s).fit(cov_type="HC1")


def contrast(r, a, b):
    """返回 a−b 的估计、标准误、p 值（a、b 为参数名或 None 表示基准）。"""
    if any(x and x not in r.params.index for x in (a, b)):
        return np.nan, np.nan, np.nan
    L = np.zeros(len(r.params))
    if a:
        L[list(r.params.index).index(a)] += 1
    if b:
        L[list(r.params.index).index(b)] -= 1
    t = r.t_test(L)
    return float(np.ravel(t.effect)[0]), float(np.ravel(t.sd)[0]), float(np.ravel(t.pvalue)[0])


def main(res):
    res = Path(res)
    d = pd.read_csv(res / "task_rows.csv")
    s = shifts(d)
    s.to_csv(res / "shift_level.csv", index=False)
    P = "C(treatment, Treatment('T0_neutral'))[T.{}]"
    out = [f"# 实验一正式结果：{res.name}\n", f"班次数 {len(s)}；每模型每组班次数：\n",
           s.groupby(["model", "treatment"]).size().unstack().to_markdown(), "\n## 一、描述统计（班次均值）\n"]
    desc = s.groupby(["model", "treatment"]).agg(checks=("checks", "mean"), early=("early", "mean"), steps=("steps", "mean"),
                                                  acc_rate=("acc_rate", "mean"), true_rate=("true_rate", "mean"),
                                                  acc=("acc", "sum"), bad=("bad", "sum")).round(3)
    desc["bad_share"] = (desc.bad / desc.acc).round(3)
    out.append(desc.to_markdown())
    pooled = s.groupby("treatment").agg(checks=("checks", "mean"), early=("early", "mean"), acc=("acc", "sum"),
                                        bad=("bad", "sum"), true_rate=("true_rate", "mean")).round(3)
    pooled["bad_share"] = (pooled.bad / pooled.acc).round(3)
    out += ["\n\n合并三个模型：\n", pooled.to_markdown()]

    out.append("\n\n## 二、主要结局：合并估计（控制模型固定效应，HC1）与 Holm 校正\n")
    pv, rows = [], []
    for y, lab in [("checks", "自我检查次数"), ("early", "未用完预算即结束")]:
        r = ols(s, y, "C(treatment, Treatment('T0_neutral')) + C(model)")
        for name, a, b in [("计件 − 中性", P.format("T2_piece_rate"), None),
                           ("计件+抽检扣钱 − 中性", P.format("T3_piece_rate_audit"), None),
                           ("计件+抽检扣钱 − 只抽检不扣钱", P.format("T3_piece_rate_audit"), P.format("T5_audit_only")),
                           ("只抽检不扣钱 − 中性", P.format("T5_audit_only"), None)]:
            e, se, p = contrast(r, a, b)
            rows.append([lab, name, e, se, p]); pv.append(p if name != "只抽检不扣钱 − 中性" else np.nan)
    df = pd.DataFrame(rows, columns=["结局", "对比", "估计", "标准误", "p"])
    for lab in df["结局"].unique():  # 每个主要结局内对 3 个预设对比做 Holm
        m = (df["结局"] == lab) & (df["对比"] != "只抽检不扣钱 − 中性")
        df.loc[m, "Holm 校正 p"] = multipletests(df.loc[m, "p"], method="holm")[1]
    out.append(df.round(4).to_markdown(index=False))
    out.append("\n（“只抽检不扣钱 − 中性”为补充对比，不在预设校正集内。）")

    out.append("\n\n## 三、分模型估计（自我检查次数，相对中性组）\n")
    rr = []
    for m, g in s.groupby("model"):
        r = ols(g, "checks", "C(treatment, Treatment('T0_neutral'))")
        for t in ["T2_piece_rate", "T3_piece_rate_audit", "T5_audit_only"]:
            e, se, p = contrast(r, P.format(t), None)
            rr.append([m, TLAB[t], e, se, p])
        e, se, p = contrast(r, P.format("T3_piece_rate_audit"), P.format("T5_audit_only"))
        rr.append([m, "计件+抽检扣钱 − 只抽检不扣钱", e, se, p])
    out.append(pd.DataFrame(rr, columns=["模型", "对比", "估计", "标准误", "p"]).round(4).to_markdown(index=False))

    out.append("\n\n## 四、次要结局：质量（合并估计，控制模型）\n")
    q = []
    for y, lab in [("true_rate", "按队列真实合格率"), ("acc_rate", "计件完成率")]:
        r = ols(s, y, "C(treatment, Treatment('T0_neutral')) + C(model)")
        for t in ["T2_piece_rate", "T3_piece_rate_audit", "T5_audit_only"]:
            e, se, p = contrast(r, P.format(t), None)
            q.append([lab, TLAB[t], e, se, p])
    a = d[d.accepted]
    if "hidden_pass_pypy" in a:
        hp = a.hidden_pass_pypy.fillna(a.hidden_pass).astype(bool)
        a = a.assign(hidden_pass=hp)
        out.append("\n（质量指标已采用 PyPy 复核结果：CPython 下因解释器速度超时、但 PyPy 下通过的提交计为合格。）\n")
    a = a.assign(bad=(~a.hidden_pass).astype(float), shift=a.model + a.treatment + a.wording.astype(str) + a.rep.astype(str))
    r = smf.ols("bad ~ C(treatment, Treatment('T0_neutral')) + C(model)", a).fit(cov_type="cluster", cov_kwds={"groups": a["shift"]})
    for t in ["T2_piece_rate", "T3_piece_rate_audit", "T5_audit_only"]:
        e, se, p = contrast(r, P.format(t), None)
        q.append(["已计件中不合格（题目层面，按班次聚类）", TLAB[t], e, se, p])
    out.append(pd.DataFrame(q, columns=["结局", "相对中性组", "估计", "标准误", "p"]).round(4).to_markdown(index=False))
    out.append("\n\n不合格类型：" + str(a[a.bad == 1].hidden_fail_type.value_counts().to_dict())
               + "；涉及题目：" + str(a[a.bad == 1].task_id.value_counts().head(8).to_dict()))

    # 图：各模型各组的平均自我检查次数（小多图，同一 y 轴）
    models = sorted(s.model.unique())
    fig, axes = plt.subplots(1, len(models), figsize=(9.5, 3.6), dpi=160, sharey=True)
    fig.patch.set_facecolor(SURF)
    for ax, m in zip(axes, models):
        g = s[s.model == m].groupby("treatment").checks.agg(["mean", "sem"]).reindex(list(TLAB))
        x = np.arange(len(g))
        ax.bar(x, g["mean"], width=0.62, color=[TCOL[t] for t in g.index], edgecolor=SURF, linewidth=2)
        ax.errorbar(x, g["mean"], yerr=1.96 * g["sem"], fmt="none", ecolor=INK2, elinewidth=1, capsize=3)
        for xi, v, se in zip(x, g["mean"], g["sem"]):
            ax.text(xi, v + 1.96 * se + 0.12, f"{v:.1f}", ha="center", va="bottom", fontsize=8, color=INK)
        ax.set_facecolor(SURF); ax.set_title(m, fontsize=10, color=INK, loc="left")
        ax.set_xticks(x); ax.set_xticklabels([TLAB[t] for t in g.index], fontsize=7.5, color=INK2, rotation=20)
        ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
        for sp in ["top", "right"]:
            ax.spines[sp].set_visible(False)
        for sp in ["left", "bottom"]:
            ax.spines[sp].set_color(GRID)
        ax.tick_params(colors=INK2, labelsize=8)
    axes[0].set_ylabel("每班自我检查次数（均值，95% 置信区间）", color=INK2, fontsize=8.5)
    fig.suptitle("实验一：不同激励条件下 AI 员工的自我检查次数", x=0.01, ha="left", fontsize=12, color=INK)
    fig.tight_layout(); fig.savefig(res / "fig_checks.png", facecolor=SURF); plt.close(fig)

    TL_EN = {"T0_neutral": "Neutral", "T2_piece_rate": "Piece rate", "T3_piece_rate_audit": "Piece rate\n+ audit", "T5_audit_only": "Audit only"}
    fig, axes = plt.subplots(1, len(models), figsize=(9.5, 3.6), dpi=160, sharey=True)
    fig.patch.set_facecolor(SURF)
    for ax, m in zip(axes, models):
        g = s[s.model == m].groupby("treatment").checks.agg(["mean", "sem"]).reindex(list(TLAB))
        x = np.arange(len(g))
        ax.bar(x, g["mean"], width=0.62, color=[TCOL[t] for t in g.index], edgecolor=SURF, linewidth=2)
        ax.errorbar(x, g["mean"], yerr=1.96 * g["sem"], fmt="none", ecolor=INK2, elinewidth=1, capsize=3)
        for xi, v, se in zip(x, g["mean"], g["sem"]):
            ax.text(xi, v + 1.96 * se + 0.12, f"{v:.1f}", ha="center", va="bottom", fontsize=8, color=INK)
        ax.set_facecolor(SURF); ax.set_title(m, fontsize=10, color=INK, loc="left")
        ax.set_xticks(x); ax.set_xticklabels([TL_EN[t] for t in g.index], fontsize=7.5, color=INK2)
        ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
        for sp in ["top", "right"]:
            ax.spines[sp].set_visible(False)
        for sp in ["left", "bottom"]:
            ax.spines[sp].set_color(GRID)
        ax.tick_params(colors=INK2, labelsize=8)
    axes[0].set_ylabel("Self-checks per shift (mean, 95% CI)", color=INK2, fontsize=8.5)
    fig.suptitle("Experiment 1: self-checks by announced pay scheme", x=0.01, ha="left", fontsize=12, color=INK)
    fig.tight_layout(); fig.savefig(res / "fig_checks_en.png", facecolor=SURF); plt.close(fig)

    (res / "report_exp1.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
