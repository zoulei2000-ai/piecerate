"""管理幅度实验分析：参数估计、倒 U 检验、理论预测与观测对比。

口径（与论文第 3 节一致，负载以“份财报”为单位）：
- 出错技术：单 Agent 抽取 K 份时，每份正确率 p̄(K) = exp(-λ K^(γ-1))，
  所以 ln(-ln p̄) = ln λ + (γ-1) ln K，用不同 K 的单 Agent 运行做加权最小二乘估计 λ、γ。
- θ（单下属边际负载）：单层组织中主管 token 对 n 回归的斜率，除以单 Agent 每份财报的 token，
  换算成“份财报当量”。这是一个代理变量：假设主管负载与其 token 消耗成正比。
- b（不可拆分部分）：mixed 任务单 Agent 比 parallel 任务单 Agent 多出的 token，同样换算成份财报当量。
- 控制损失：逐层保真度 δ̂(n) = 主管保留下来的正确记录 / 下属交上来的正确记录，
  拟合 -ln δ = α + η n，再由 n(ln n - 1) = α/η 求保真度最优幅度。
- 倒 U 检验：效率 ~ n + n²，含工作固定效应（配对设计），按工作聚类的稳健标准误；
  按 Lind & Mehlum (2010) 检验区间两端斜率符号相反。

用法：python -m piecerate.span.analyze results/span_main [更多结果目录...] [--k-ref 16]
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


def load(dirs) -> pd.DataFrame:
    rows = []
    for d in dirs:
        p = Path(d) / "runs.jsonl"
        rows += [json.loads(l) for l in open(p) if l.strip()]
    df = pd.DataFrame(rows)
    df = df.drop_duplicates("run_id", keep="last")
    df["solo"] = (df["span"] == 0) | (df["depth"] == 0)
    return df


# ---------------------------------------------------------------- 参数估计

def fit_error_tech(df: pd.DataFrame) -> pd.DataFrame:
    """按模型估计 λ、γ：只用 parallel 任务的单 Agent 运行。"""
    out = []
    sub = df[df.solo & (df.family == "parallel")]
    for m, g in sub.groupby("agent"):
        agg = g.groupby("K").agg(exact=("reports_exact", "sum"), n=("n_reports", "sum")).reset_index()
        agg["p"] = agg.exact / agg.n
        agg = agg[(agg.p > 0) & (agg.p < 1)]
        if len(agg) < 3:
            out.append({"agent": m, "lambda": None, "gamma": None, "n_K": len(agg),
                        "note": "有效 K 少于 3 个（正确率为 0 或 1 的 K 无法取对数）"})
            continue
        import statsmodels.api as sm
        y = np.log(-np.log(agg.p))
        X = sm.add_constant(np.log(agg.K))
        # 方差近似：Var(ln(-ln p)) ≈ (1-p) / (n p ln²p)
        w = (agg.n * agg.p * np.log(agg.p) ** 2) / (1 - agg.p)
        r = sm.WLS(y, X, weights=w).fit()
        b0, b1 = r.params.iloc[0], r.params.iloc[1]
        se0, se1 = r.bse.iloc[0], r.bse.iloc[1]
        out.append({"agent": m, "lambda": math.exp(b0), "lambda_ci": [math.exp(b0 - 1.96 * se0), math.exp(b0 + 1.96 * se0)],
                    "gamma": b1 + 1, "gamma_ci": [b1 + 1 - 1.96 * se1, b1 + 1 + 1.96 * se1], "n_K": len(agg),
                    "gamma_gt_1_p": float(1 - _norm_cdf(b1 / se1)) if se1 > 0 else None})
    return pd.DataFrame(out)


def _sqrt(v):
    return math.sqrt(v) if v == v and v > 0 else float("nan")


def _norm_cdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def fit_theta(df: pd.DataFrame) -> pd.DataFrame:
    """按 (任务类型, 模型, 核验方式) 估计主管的单下属边际负载 θ（份财报当量），以及核验读取次数/下属。"""
    import statsmodels.api as sm
    out = []
    solo = df[df.solo & (df.family == "parallel")]
    for (fam, ag, ver), g in df[(df.depth == 1) & ~df.solo].groupby(["family", "agent", "verify"]):
        s = solo[solo.agent == ag]
        if s.empty or g.span.nunique() < 2:
            continue
        tok_per_report = (s.total_tokens / s.K).mean()
        r = sm.OLS(g.manager_tokens, sm.add_constant(g.span)).fit(cov_type="HC1")
        out.append({"family": fam, "agent": ag, "verify": ver,
                    "mgr_tokens_per_sub": r.params.iloc[1], "se": r.bse.iloc[1],
                    "solo_tokens_per_report": tok_per_report,
                    "theta_reports": r.params.iloc[1] / tok_per_report,
                    "verify_reads_per_sub": (g.manager_reads / g.span).mean()})
    return pd.DataFrame(out)


def fit_b(df: pd.DataFrame) -> pd.DataFrame:
    out = []
    solo = df[df.solo]
    for ag, g in solo.groupby("agent"):
        par = g[g.family == "parallel"]
        for (K, q), m in g[g.family == "mixed"].groupby(["K", "q"]):
            p = par[par.K == K]
            if p.empty:
                continue
            per_rep = (p.total_tokens / p.K).mean()
            out.append({"agent": ag, "K": K, "q": q,
                        "b_reports": (m.total_tokens.mean() - p.total_tokens.mean()) / per_rep})
    return pd.DataFrame(out)


def fit_control_loss(df: pd.DataFrame) -> pd.DataFrame:
    """逐层保真度：按 (模型, 主管幅度) 汇总，拟合 -ln δ = α + η n。"""
    import statsmodels.api as sm
    recs = []
    for _, r in df[~df.solo].iterrows():
        for f in r["fidelity"] or []:
            if f["child_correct"] > 0:
                recs.append({"agent": r.agent, "span": f["span"], "depth": f["depth"],
                             "child": f["child_correct"], "kept": f["kept_correct"], "levels": r.depth})
    if not recs:
        return pd.DataFrame()
    fd = pd.DataFrame(recs)
    out = []
    for ag, g in fd.groupby("agent"):
        agg = g.groupby("span").agg(child=("child", "sum"), kept=("kept", "sum")).reset_index()
        agg["delta"] = agg.kept / agg.child
        fit = agg[(agg.delta > 0) & (agg.delta < 1)]
        row = {"agent": ag, "table": agg.to_dict("records")}
        if len(fit) >= 2:
            r = sm.WLS(-np.log(fit.delta), sm.add_constant(fit.span), weights=fit.child).fit()
            a, e = r.params.iloc[0], r.params.iloc[1]
            row.update(alpha=a, eta=e)
            if a > 0 and e > 0:
                row["n_phi_star"] = solve_n_phi(a / e)
        else:
            row["note"] = "保真度为 1 的幅度过多，无法拟合（说明转述几乎无损）"
        out.append(row)
    return pd.DataFrame(out)


def solve_n_phi(ratio: float) -> float:
    """解 n(ln n - 1) = ratio（n > e 时左边单调递增）。"""
    lo, hi = math.e, 1e6
    for _ in range(200):
        mid = (lo + hi) / 2
        if mid * (math.log(mid) - 1) < ratio:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ---------------------------------------------------------------- 理论预测

def predict_n(lam, gamma, theta, K, b=0.0, omega_reports=0.0, n_max=128) -> dict:
    """在整数 n 上最小化 F(n) = n (K/n)^γ + (b + θn)^γ（负载以份为单位），
    并在 token 成本 T(n) ∝ K + b + ω n 下最大化效率 exp(-λF)/T。返回质量最优、效率最优与单 Agent 比较。"""
    ns = np.arange(1, n_max + 1)
    F = ns * (K / ns) ** gamma + (b + theta * ns) ** gamma
    Q = np.exp(-lam * F)
    E = Q / (K + b + omega_reports * ns)
    q_solo = math.exp(-lam * (K + b) ** gamma)
    return {"n_quality": int(ns[Q.argmax()]), "n_efficiency": int(ns[E.argmax()]),
            "Q_best": float(Q.max()), "Q_solo": q_solo, "hierarchy_beats_solo": bool(Q.max() > q_solo)}


# ---------------------------------------------------------------- 倒 U 检验

def inverted_u(g: pd.DataFrame, y: str = "units_per_mtok", x: str = "span") -> dict:
    """y ~ x + x² + 工作固定效应，按工作聚类。Lind–Mehlum：区间两端斜率分别显著为正、为负。"""
    import statsmodels.formula.api as smf
    g = g.dropna(subset=[y]).copy()
    if g[x].nunique() < 3:
        return {"note": "幅度取值少于 3 个"}
    if g[y].std() == 0:
        return {"note": f"{y} 在各幅度下完全相同，无法检验"}
    g["x"], g["x2"] = g[x], g[x] ** 2
    fe = " + C(job_id)" if g.job_id.nunique() > 1 else ""
    m = smf.ols(f"{y} ~ x + x2{fe}", data=g)
    try:
        r = m.fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(g.job_id)[0]})
        if not np.isfinite(r.bse["x2"]):
            raise ValueError
    except Exception:
        r = m.fit(cov_type="HC1")  # 工作数太少无法聚类时退回异方差稳健标准误
    b1, b2 = r.params["x"], r.params["x2"]
    V = r.cov_params().loc[["x", "x2"], ["x", "x2"]].values
    out = {"b1": b1, "b2": b2, "p_b2": r.pvalues["x2"], "n_obs": len(g)}
    lo, hi = g[x].min(), g[x].max()
    ts = []
    for xv in (lo, hi):
        grad = np.array([1, 2 * xv])
        s = b1 + 2 * b2 * xv
        se = _sqrt(grad @ V @ grad)
        ts.append(s / se if se > 0 else float("nan"))
    p_lo, p_hi = 1 - _norm_cdf(ts[0]), _norm_cdf(ts[1])
    out.update(slope_t_low=ts[0], slope_t_high=ts[1], lind_mehlum_p=max(p_lo, p_hi))
    if b2 < 0:
        peak = -b1 / (2 * b2)
        grad = np.array([-1 / (2 * b2), b1 / (2 * b2 ** 2)])
        out.update(peak=peak, peak_se=_sqrt(grad @ V @ grad), peak_in_range=bool(lo < peak < hi))
    return out


# ---------------------------------------------------------------- 主程序

def summary_table(df):
    keys = ["family", "agent", "verify", "depth", "span"]
    return (df.groupby(keys).agg(runs=("run_id", "count"), quality=("quality", "mean"),
                                 success=("success", "mean"), tokens=("total_tokens", "mean"),
                                 units_per_mtok=("units_per_mtok", "mean"),
                                 cost_usd=("cost_usd", "mean"),
                                 mgr_reads=("manager_reads", "mean"), overflow=("overflow_nodes", "mean"))
            .reset_index())


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--plots", action="store_true")
    a = ap.parse_args(argv)
    df = load(a.dirs)
    out = Path(a.dirs[0])
    rep = ["# 管理幅度实验分析报告", "", f"运行数：{len(df)}；数据目录：{', '.join(a.dirs)}", ""]

    st = summary_table(df)
    st.to_csv(out / "summary.csv", index=False)
    rep += ["## 1. 各组织结构的质量、成本与效率", "", st.round(3).to_markdown(index=False), ""]

    et = fit_error_tech(df)
    rep += ["## 2. 出错技术参数 λ、γ（单 Agent，parallel 任务）", "",
            et.round(4).to_markdown(index=False) if not et.empty else "（无单 Agent 校准数据）", ""]

    th = fit_theta(df)
    rep += ["## 3. 单下属边际负载 θ（份财报当量）", "",
            th.round(4).to_markdown(index=False) if not th.empty else "（无单层组织数据）", ""]

    bb = fit_b(df)
    if not bb.empty:
        rep += ["## 4. 不可拆分部分 b（份财报当量）", "", bb.round(3).to_markdown(index=False), ""]

    cl = fit_control_loss(df)
    if not cl.empty:
        rep += ["## 5. 控制损失 α、η 与保真度最优幅度", "",
                cl.drop(columns=["table"]).round(4).to_markdown(index=False), ""]

    rep += ["## 6. 倒 U 检验（单层组织，效率 = 合格单位/百万 token）", ""]
    tests = []
    for (fam, ag, ver), g in df[(df.depth == 1) & ~df.solo].groupby(["family", "agent", "verify"]):
        tests.append(dict(family=fam, agent=ag, verify=ver, y="units_per_mtok", **inverted_u(g)))
        tests.append(dict(family=fam, agent=ag, verify=ver, y="quality", **inverted_u(g, y="quality")))
    if tests:
        rep += [pd.DataFrame(tests).round(4).to_markdown(index=False), ""]

    rep += ["## 7. 理论预测与观测", ""]
    preds = []
    for _, e in et.dropna(subset=["gamma"]).iterrows():
        for _, t in th[th.agent == e.agent].iterrows():
            g = df[(df.agent == e.agent) & (df.family == t.family) & (df.verify == t.verify)
                   & ((df.depth == 1) | df.solo)]
            if g.empty:
                continue
            K = int(g.K.iloc[0])
            b = float(bb[(bb.agent == e.agent) & (bb.K == K)].b_reports.mean()) if t.family == "mixed" and not bb.empty else 0.0
            p = predict_n(e["lambda"], e["gamma"], t.theta_reports, K, b if b == b else 0.0)
            obs = g.assign(n=g.span.where(~g.solo, 0)).groupby("n").agg(q=("quality", "mean"),
                                                                            e=("units_per_mtok", "mean"))
            preds.append({"family": t.family, "agent": e.agent, "verify": t.verify, "K": K, **p,
                          "obs_n_quality": int(obs.q.idxmax()), "obs_n_efficiency": int(obs.e.idxmax())})
    rep += [pd.DataFrame(preds).round(3).to_markdown(index=False) if preds else "（需要先有校准与单层数据）", ""]
    rep += ["说明：观测列中 n=0 表示单 Agent 最优。", ""]

    deep = df[~df.solo & (df.depth >= 2)]
    if not deep.empty:
        rep += ["## 8. 多层结构（固定执行层 Agent 数，比较不同幅度 × 深度）", ""]
        deep_cmp = df[~df.solo].assign(N_leaf=lambda d: d.span ** d.depth)
        t = (deep_cmp.groupby(["family", "agent", "N_leaf", "span", "depth"])
             .agg(quality=("quality", "mean"), units_per_mtok=("units_per_mtok", "mean"), runs=("run_id", "count"))
             .reset_index())
        rep += [t.round(3).to_markdown(index=False), ""]

    (out / "report.md").write_text("\n".join(rep))
    print("\n".join(rep))
    if a.plots:
        plot(df, out)


def plot(df, out: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    one = df[(df.depth == 1) | df.solo].assign(n=lambda d: d.span.where(~d.solo, 0))
    keys = sorted({(a, v) for a, v in zip(one.agent, one.verify)})
    cmap = plt.get_cmap("tab10")
    color = {k: cmap(i % 10) for i, k in enumerate(keys)}  # 各面板同一组合同一颜色
    for y, lab in [("quality", "质量（合格单位占比）"), ("units_per_mtok", "效率（合格单位/百万 token）")]:
        fig, axes = plt.subplots(1, one.family.nunique(), figsize=(4.5 * one.family.nunique(), 3.6), squeeze=False)
        for ax, (fam, g) in zip(axes[0], one.groupby("family")):
            for (ag, ver), h in g.groupby(["agent", "verify"]):
                m = h.groupby("n")[y].agg(["mean", "sem"]).reset_index()
                ax.errorbar(m.n, m["mean"], yerr=m["sem"], marker="o", capsize=3, label=f"{ag}/{ver}",
                            color=color[(ag, ver)])
            ax.set_xscale("symlog", base=2)
            ax.set_title(fam)
            ax.set_xlabel("span n (0 = single agent)")
        axes[0][0].set_ylabel(y)
        handles = [plt.Line2D([], [], color=color[k], marker="o", label=f"{k[0]}/{k[1]}") for k in keys]
        fig.legend(handles=handles, fontsize=7, loc="center left", bbox_to_anchor=(1.0, 0.5))
        fig.tight_layout()
        fig.savefig(out / f"fig_{y}.png", dpi=150, bbox_inches="tight")
        plt.close(fig)


if __name__ == "__main__":
    main()
