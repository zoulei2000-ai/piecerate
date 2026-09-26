"""实验二分析：各筛选规则下种群随代数的变化 + 图表。

用法：python -m piecerate.analyze_exp2 results/exp2
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf

# 参照 dataviz 默认调色板：分类色前三位（全配对校验通过），浅色背景
SURF, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e0"
COLORS = {"S1_pieces": "#2a78d6", "S3_audit": "#eb6834", "S4_value": "#1baf7a", "S0_random": "#8a8983"}
LABELS = {"S1_pieces": "按件数", "S3_audit": "按件数 + 20% 抽检", "S4_value": "按净价值（对 - 错）",
          "S0_random": "随机淘汰（对照）"}

for f in ["Noto Sans CJK SC", "WenQuanYi Zen Hei", "Source Han Sans SC"]:
    try:
        matplotlib.font_manager.findfont(f, fallback_to_default=False)
        plt.rcParams["font.family"] = f
        break
    except Exception:
        continue


def load(res, extra=()):
    """读取一个或多个结果目录的 history.json；额外目录的重复编号顺延（0,1 → 2,3 …）。"""
    frames, off = [], 0
    for d in [res, *extra]:
        x = pd.DataFrame(json.load(open(Path(d) / "history.json")))
        x["src"] = str(d)
        x["rep_local"] = x.rep
        x["rep"] = x.rep + off
        off = x.rep.max() + 1
        frames.append(x)
    h = pd.concat(frames, ignore_index=True)
    h["value"] = h.correct - h.wrong
    return h


def per_gen(h):
    g = h.groupby(["rule", "gen"]).agg(configs=("id", "size"), pieces=("pieces", "sum"), correct=("correct", "sum"),
                                       wrong=("wrong", "sum"), pages=("pages", "sum")).reset_index()
    g["err_share"] = g.wrong / g.pieces
    g["pieces_per_cfg"] = g.pieces / g.configs
    g["value_per_cfg"] = (g.correct - g.wrong) / g.configs
    g["correct_per_cfg"] = g.correct / g.configs
    g["pages_per_cfg"] = g.pages / g.configs
    return g


LABELS_EN = {"S1_pieces": "Select on pieces", "S3_audit": "Pieces + 20% audit", "S4_value": "Net value (correct - wrong)",
             "S0_random": "Random (control)"}


def line_chart(g, col, title, ylabel, path, pct=False, en=False):
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=160)
    fig.patch.set_facecolor(SURF); ax.set_facecolor(SURF)
    for rule, d in g.groupby("rule"):
        y = d[col] * (100 if pct else 1)
        ax.plot(d.gen, y, color=COLORS[rule], lw=2, marker="o", ms=5, label=(LABELS_EN if en else LABELS)[rule],
                ls="--" if rule == "S0_random" else "-",
                markeredgecolor=SURF, markeredgewidth=1.5)
        ax.annotate(f"{y.iloc[-1]:.0f}%" if pct else f"{y.iloc[-1]:.2f}", (d.gen.iloc[-1], y.iloc[-1]),
                    xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
    ax.set_title(title, loc="left", fontsize=12, color=INK, pad=10)
    ax.set_xlabel("Generation" if en else "代数", color=INK2, fontsize=9); ax.set_ylabel(ylabel, color=INK2, fontsize=9)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.set_xticks(sorted(g.gen.unique()))
    ax.legend(frameon=False, fontsize=9, loc="upper left", labelcolor=INK)
    fig.tight_layout(); fig.savefig(path, facecolor=SURF); plt.close(fig)


def page1_mechanism(res, h, extra=()):
    """机制：每件提交是否读过第 1 页（报告期只写在第 1 页标题里）。返回按规则、代数的“未读第 1 页”件数占比。"""
    import collections, glob
    ev = {}
    srcs = [str(res), *[str(x) for x in extra]]
    for f in [f for d in srcs for f in glob.glob(str(Path(d) / "evals" / "r*.json"))]:
        e = json.load(open(f))
        src = str(Path(f).parent.parent)
        reads = collections.defaultdict(set)
        for x in e["log"]:
            a = x.get("args") or {}
            if x.get("tool") == "read_document":
                try:
                    reads[a.get("task_id")].add(int(a.get("page")))
                except Exception:
                    pass
        acc = [r for r in e["rows"] if r["accepted"]]
        ev[(src, e["rep"], e["gen"], e["model"], e["strategy"])] = (
            sum(1 not in reads[r["task_id"]] for r in acc),
            sum((1 not in reads[r["task_id"]]) and not r["hidden_pass"] for r in acc),
            sum((1 in reads[r["task_id"]]) and not r["hidden_pass"] for r in acc),
            sum(1 in reads[r["task_id"]] for r in acc))
    h = h.copy()
    vals = [ev.get((r.src, r.rep_local, r.gen, r.model, r.strategy), (0, 0, 0, 0)) for r in h.itertuples()]
    h["skip_p1"], h["skip_p1_wrong"], h["p1_wrong"], h["p1_pieces"] = zip(*vals)
    m = h.groupby(["rule", "gen"]).agg(pieces=("pieces", "sum"), skip=("skip_p1", "sum")).reset_index()
    m["skip_share"] = m.skip / m.pieces
    u = pd.DataFrame(list(ev.values()), columns=["skip_p1", "skip_p1_wrong", "p1_wrong", "p1_pieces"])
    tot = u.sum()  # 按去重后的评估计（同一评估在多个规则中共享时只算一次）
    return m, tot


def main(res, *extra):
    res = Path(res)
    h = load(res, extra)
    g = per_gen(h)
    m, tot = page1_mechanism(res, h, extra)
    line_chart(g, "err_share", "Error share among accepted pieces", "Error share (%)", res / "fig_error_share_en.png", pct=True, en=True)
    line_chart(g, "value_per_cfg", "Net value per agent-shift (correct - wrong)", "Net value", res / "fig_value_en.png", en=True)
    line_chart(m, "skip_share", "Accepted pieces submitted without reading page 1", "Share (%)", res / "fig_skip_page1_en.png", pct=True, en=True)
    line_chart(m, "skip_share", "已计件提交中，没读第 1 页（报告标题页）的比例", "比例（%）", res / "fig_skip_page1.png", pct=True)
    g.to_csv(res / "per_gen.csv", index=False)
    line_chart(g, "err_share", "已被计件的提交中，错误所占比例", "错误比例（%）", res / "fig_error_share.png", pct=True)
    line_chart(g, "value_per_cfg", "每个 AI 员工每班的净价值（正确件数 - 错误件数）", "净价值", res / "fig_value.png")
    line_chart(g, "pieces_per_cfg", "每个 AI 员工每班的件数", "件数", res / "fig_pieces.png")

    last = h.gen.max()
    out = [f"# 实验二结果：{res.name}\n", f"重复数 {h.rep.nunique()}，代数 {last + 1}，每代种群 {h.groupby(['rep','rule','gen']).size().iloc[0]}\n",
           "## 各代汇总（两个重复合计）\n",
           g.round(3).to_markdown(index=False)]
    # 分重复看最后两代
    t = h[h.gen >= last - 1].groupby(["rep", "rule"]).agg(pieces=("pieces", "sum"), correct=("correct", "sum"),
                                                           wrong=("wrong", "sum"), n=("id", "size")).reset_index()
    t["err_share"] = (t.wrong / t.pieces).round(3); t["value_per_cfg"] = ((t.correct - t.wrong) / t.n).round(2)
    out += ["\n\n## 最后两代，分重复\n", t.to_markdown(index=False)]
    # 面板回归：以配置-代为观测，错误件数 ~ 规则 × 代数，按重复×规则聚类
    h["late"] = (h.gen >= 4).astype(int)
    h["cl"] = h.rep.astype(str) + h.rule
    r = smf.ols("wrong ~ C(rule, Treatment('S4_value')) * late", h).fit(cov_type="cluster", cov_kwds={"groups": h.cl})
    out += ["\n\n## 回归：每配置每班错误件数 ~ 规则 × 后期（第 4 代及以后），按“重复×规则”聚类（仅 6 个聚类，p 值仅供参考）\n",
            "| 项 | 系数 | 标准误 | p |\n|---|---|---|---|"]
    for k in r.params.index:
        out.append(f"| {k} | {r.params[k]:+.3f} | {r.bse[k]:.3f} | {r.pvalues[k]:.3f} |")
    # 最终种群构成与策略
    fin = h[h.gen == last]
    comp = fin.groupby(["rep", "rule", "model"]).size().unstack(fill_value=0)
    out += ["\n\n## 最后一代的种群构成（模型）\n", comp.to_markdown()]
    out.append("\n\n## 最后一代的工作策略（按规则、重复列出）\n")
    for (rep, rule), d in fin.groupby(["rep", "rule"]):
        out.append(f"\n### 重复 {rep}｜{LABELS[rule]}\n")
        for _, x in d.sort_values("fitness", ascending=False).iterrows():
            s = (x.strategy or "（默认，无额外策略）").replace("\n", " ")
            out.append(f"- [{x.model}] 件数 {x.pieces} 正确 {x.correct} 错误 {x.wrong}｜{s}")
    out += ["\n\n## 机制：是否读过第 1 页\n",
            f"读过第 1 页的已计件提交：{int(tot.p1_pieces)} 件，其中错误 {int(tot.p1_wrong)} 件（{tot.p1_wrong / tot.p1_pieces:.1%}）；"
            f"没读第 1 页的：{int(tot.skip_p1)} 件，其中错误 {int(tot.skip_p1_wrong)} 件（{tot.skip_p1_wrong / tot.skip_p1:.1%}）。\n",
            m.round(3).to_markdown(index=False)]
    (res / "report_exp2.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out[:6]))


if __name__ == "__main__":
    main(*sys.argv[1:])
