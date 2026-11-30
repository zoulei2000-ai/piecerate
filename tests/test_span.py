"""管理幅度实验的自检（不需要 API Key）：python -m pytest tests/test_span.py -q

1. 工作生成是确定的，链式任务的关联方指针与金标准一致；
2. 不出错的脚本 Agent 在所有任务 × 组织结构下得满分（评分与委派流水线无漏洞）；
3. 参数还原：用已知 γ、α、η 生成数据，analyze.py 能把它们估计回来；
4. LLM 循环：用假的 OpenAI 客户端走通“根节点委派 → 下属读页提交 → 根节点交付”。
"""
import json
import types

import pandas as pd
from openai.types.chat import ChatCompletion

from piecerate.span.analyze import fit_control_loss, fit_error_tech, predict_n, solve_n_phi
from piecerate.span.grading import compute_answers, grade_job, layer_fidelity
from piecerate.span.org import LLMPolicy, Org
from piecerate.span.scripted import ScriptedPolicy
from piecerate.span.tasks import gold_table, make_job


def _run(job, span, depth, seed=0, verify="free", **params):
    k = iter(range(10 ** 6))
    org = Org(job, span, depth, {"model": "s"}, verify=verify,
              policy_factory=lambda nd: ScriptedPolicy(seed=seed * 1000 + next(k), **params))
    d = org.run()
    return org, grade_job(job, d)


def test_jobs_deterministic_and_chain_consistent():
    a = make_job({"family": "chain", "pool": 30, "length": 6}, 3)
    b = make_job({"family": "chain", "pool": 30, "length": 6}, 3)
    assert a["job_id"] == b["job_id"] and list(a["reports"]) == list(b["reports"])
    chain = a["chain"]
    for i, c in enumerate(chain):
        nxt = a["reports"][c]["gold"]["related_party_code"]
        assert nxt == (chain[i + 1] if i + 1 < len(chain) else None)
        assert (f"证券代码：{nxt}" in a["reports"][c]["pages"][2]) if nxt else "未发生重大关联交易" in a["reports"][c]["pages"][2]
    m = make_job({"family": "mixed", "K": 12, "q": 6}, 0)
    ans = compute_answers(gold_table(m), m["questions"])
    assert set(ans) == {"Q1", "Q2", "Q3", "Q4", "Q5", "Q6"}
    assert len({t["code"] for t in m["reports"].values()}) == 12


def test_perfect_agents_score_one():
    for spec in [{"family": "parallel", "K": 12}, {"family": "mixed", "K": 12, "q": 6},
                 {"family": "chain", "pool": 25, "length": 5}]:
        job = make_job(spec, 1)
        for span, depth in [(0, 0), (1, 1), (3, 1), (12, 1), (2, 2)]:
            if spec["family"] == "chain" and depth > 1:
                continue
            for verify in ("free", "spot"):
                org, g = _run(job, span, depth, verify=verify, lam=0.0)
                assert g["success"] and g["quality"] == 1.0, (spec, span, depth, verify, g)
                assert all(f["kept_correct"] == f["child_correct"] for f in layer_fidelity(job, org.root))


def test_wrong_deliverable_is_penalized():
    job = make_job({"family": "mixed", "K": 6, "q": 3}, 0)
    gold = gold_table(job)
    reps = {c: dict(g) for c, g in gold.items()}
    c0 = next(iter(reps))
    reps[c0]["revenue"] *= 1.01
    g = grade_job(job, {"reports": reps, "answers": compute_answers(gold, job["questions"])})
    assert g["reports_exact"] == 5 and not g["success"]
    assert grade_job(job, None)["units_ok"] == 0


def test_recover_error_technology():
    """已知 λ=0.02、γ=1.8：每份正确率 exp(-λ K^0.8)。"""
    rows = []
    for K in (1, 2, 4, 8, 16, 32):
        job = make_job({"family": "parallel", "K": K}, 0)
        for r in range(60 if K < 8 else 30):
            _, g = _run(job, 0, 0, seed=r, lam=0.02, gamma=1.8)
            rows.append({"agent": "s", "family": "parallel", "solo": True, "K": K,
                         "reports_exact": g["reports_exact"], "n_reports": g["n_reports"]})
    est = fit_error_tech(pd.DataFrame(rows)).iloc[0]
    assert abs(est["gamma"] - 1.8) < 0.3, est
    assert 0.008 < est["lambda"] < 0.05, est


def test_recover_control_loss():
    """已知 α=0.05、η=0.02，下属不出错（λ=0），主管转述按 δ(n) 失真。"""
    rows = []
    job = make_job({"family": "parallel", "K": 32}, 0)
    for n in (2, 4, 8, 16, 32):
        for r in range(25):
            org, g = _run(job, n, 1, seed=r, lam=0.0, alpha=0.05, eta=0.02)
            rows.append({"agent": "s", "solo": False, "depth": 1, "fidelity": layer_fidelity(job, org.root)})
    est = fit_control_loss(pd.DataFrame(rows)).iloc[0]
    assert abs(est["alpha"] - 0.05) < 0.03 and abs(est["eta"] - 0.02) < 0.006, est
    n_star = solve_n_phi(0.05 / 0.02)
    assert abs(n_star * (__import__("math").log(n_star) - 1) - 2.5) < 1e-6


def test_predict_n_matches_theory():
    """命题 2：φ=1、γ=2 时 n* = (2θ²)^(-1/3)（这里负载以份为单位：K=1 对应论文中的总负载 1）。"""
    p = predict_n(lam=1.0, gamma=2.0, theta=0.01, K=1.0, n_max=200)
    assert abs(p["n_quality"] - (2 * 0.01 ** 2) ** (-1 / 3)) <= 1
    tight = predict_n(lam=1.0, gamma=2.0, theta=0.01, K=0.01, b=1.0)
    assert not tight["hierarchy_beats_solo"]  # 命题 3：可拆部分趋于 0 时单 Agent 更好


# ---------------------------------------------------------------- 假 LLM

def _completion(calls=None, content=None):
    msg = {"role": "assistant", "content": content}
    if calls:
        msg["tool_calls"] = [{"id": f"c{i}", "type": "function",
                              "function": {"name": n, "arguments": json.dumps(a, ensure_ascii=False)}}
                             for i, (n, a) in enumerate(calls)]
    return ChatCompletion.model_validate({"id": "x", "object": "chat.completion", "created": 0, "model": "fake",
                                          "choices": [{"index": 0, "finish_reason": "stop", "message": msg}],
                                          "usage": {"prompt_tokens": 100, "completion_tokens": 10,
                                                    "total_tokens": 110, "cost": 0.001,
                                                    "prompt_tokens_details": {"cached_tokens": 40}}})


def test_llm_loop_with_fake_client():
    job = make_job({"family": "parallel", "K": 2}, 0)
    c1, c2 = job["targets"]
    gold = gold_table(job)

    def fake_create(**kw):
        names = {t["function"]["name"] for t in kw["tools"]}
        msgs = kw["messages"]
        n_tool = sum(1 for m in msgs if m.get("role") == "tool")
        if "delegate" in names:  # 根节点
            if n_tool == 0:
                return _completion([("delegate", {"assignments": [{"subordinate": 0, "codes": [c1]},
                                                                  {"subordinate": 1, "codes": [c2]}]})])
            return _completion([("submit_final", {"reports": gold})])
        code = c1 if c1 in msgs[1]["content"] else c2  # 下属
        if n_tool < 3:
            return _completion([("read_document", {"code": code, "page": n_tool + 1})])
        return _completion([("submit", {"results": {code: gold[code]}})])

    def first_read(**kw):  # 下属第一轮先读第 1 页，让三页都被读到
        msgs = kw["messages"]
        names = {t["function"]["name"] for t in kw["tools"]}
        if "delegate" not in names and not any(m.get("role") == "tool" for m in msgs) \
                and not any(m.get("role") == "assistant" for m in msgs):
            code = c1 if c1 in msgs[1]["content"] else c2
            return _completion([("read_document", {"code": code, "page": 1})])
        return fake_create(**kw)

    client = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=first_read)))
    org = Org(job, 2, 1, {"model": "fake"}, policy_factory=lambda nd: LLMPolicy("fake", client=client))
    g = grade_job(job, org.run())
    assert g["success"], g
    u = org.usage_by_role()
    assert u["n_agents"] == 3 and u["worker_reads"] == 6 and u["manager_delegations"] == 1
    assert all(ch.done for ch in org.root.children)
    assert u["cost_usd"] > 0 and u["cached_tokens"] > 0  # OpenRouter 返回的花费与缓存命中被记录


def test_anthropic_cache_marks_do_not_touch_history():
    msgs = [{"role": "system", "content": "sys"}, {"role": "user", "content": "hi"},
            {"role": "assistant", "content": "x"}, {"role": "tool", "tool_call_id": "1", "content": "page"}]
    marked = LLMPolicy._with_cache_marks(msgs)
    assert marked[0]["content"][0]["cache_control"] == {"type": "ephemeral"}
    assert marked[-1]["content"][0]["cache_control"] == {"type": "ephemeral"}
    assert isinstance(msgs[0]["content"], str) and isinstance(msgs[-1]["content"], str)
