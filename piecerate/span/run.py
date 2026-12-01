"""管理幅度实验运行器。

一个运行单元 = 工作规格 × 组织结构 (span, depth) × Agent 配置 × 核验方式 × 重复编号。
同一 (工作规格, 重复编号) 在所有组织结构下使用同一项工作（配对设计）。
每个单元写一行到 runs.jsonl，完整轨迹写到 traces/<run_id>.json；已完成的单元自动跳过（断点续跑）。

用法：
  python -m piecerate.span.run configs/span_smoke_scripted.json
  python -m piecerate.span.run configs/span_calibrate.json --dry   # 只列出单元，不运行
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import threading
import time
import traceback
from pathlib import Path

from .grading import grade_job, layer_fidelity
from .org import LLMPolicy, Org
from .scripted import ScriptedPolicy
from .tasks import make_job

ROOT = Path(__file__).resolve().parents[2]
_LOCK = threading.Lock()
_SPENT = {"usd": 0.0}
_STOP = {"reason": None}


def units(cfg: dict) -> list[dict]:
    out = []
    for fam in cfg["families"]:
        for org in cfg["orgs"]:
            if org.get("families") and fam["family"] not in org["families"]:
                continue
            for ag in cfg["agents"]:
                if ag.get("families") and fam["family"] not in ag["families"]:
                    continue
                for verify in cfg.get("verify", ["free"]):
                    if (org["span"] == 0 or org["depth"] == 0) and verify != cfg.get("verify", ["free"])[0]:
                        continue  # 单 Agent 没有核验方式之分，只跑一次
                    for rep in range(cfg.get("reps", 1)):
                        u = {"family_spec": fam, "span": org["span"], "depth": org["depth"], "agent": ag["name"],
                             "verify": verify, "rep": rep}
                        u["run_id"] = hashlib.md5(json.dumps(u, sort_keys=True).encode()).hexdigest()[:12]
                        out.append(u)
    return out


def policy_factory(spec: dict, seed: int):
    if spec["backend"] == "scripted":
        counter = iter(range(10 ** 9))
        return lambda node: ScriptedPolicy(seed=seed * 7919 + next(counter), **spec.get("params", {}))
    common = dict(base_url=spec.get("base_url"), temperature=spec.get("temperature", 0.7),
                  max_tokens=spec.get("max_tokens", 16000), extra_body=spec.get("extra_body"),
                  anthropic_cache=spec.get("anthropic_cache"))
    mgr = spec.get("manager_model", spec["model"])
    return lambda node: LLMPolicy(mgr if node.children else spec["model"], **common)


def run_unit(cfg: dict, u: dict, out: Path) -> dict | None:
    budget = cfg.get("budget_usd")
    if (budget and _SPENT["usd"] >= budget) or _STOP["reason"]:
        return None  # 达到预算上限或账户余额不足：不再开始新单元
    agent = next(a for a in cfg["agents"] if a["name"] == u["agent"])
    job = make_job(u["family_spec"], u["rep"] + cfg.get("seed", 0) * 1000)
    org = Org(job, u["span"], u["depth"], agent, verify=u["verify"], max_turns=cfg.get("max_turns", 80),
              context_cap=cfg.get("context_cap"),
              policy_factory=policy_factory(agent, int(u["run_id"], 16) % 100000))
    t0 = time.time()
    err = None
    try:
        deliverable = org.run()
    except Exception:
        deliverable, err = org.root.submission, traceback.format_exc()[-3000:]
    g = grade_job(job, deliverable)
    row = dict(u, job_id=job["job_id"], family=job["family"], K=len(job["targets"]),
               q=len([q for q in job["questions"] if q != "CHAIN_SUM"]), pool=len(job["reports"]),
               model=agent.get("model", agent["backend"]), manager_model=agent.get("manager_model", agent.get("model")),
               seconds=round(time.time() - t0, 1), error=err, **g, **org.usage_by_role(),
               fidelity=layer_fidelity(job, org.root))
    row["units_per_mtok"] = row["units_ok"] / row["total_tokens"] * 1e6 if row["total_tokens"] else None
    row["units_per_usd"] = row["units_ok"] / row["cost_usd"] if row.get("cost_usd") else None
    if err:
        # API 错误中断的单元不计入结果（分析计划第 5 节：重跑），记入 errors.jsonl 备查
        if "Error code: 402" in err:
            _STOP["reason"] = "OpenRouter 账户余额不足（402）"
        with _LOCK, open(out / "errors.jsonl", "a") as f:
            f.write(json.dumps(dict(u, error=err[-1500:], cost_usd=row.get("cost_usd")), ensure_ascii=False) + "\n")
            _SPENT["usd"] += row.get("cost_usd") or 0.0
        return None
    (out / "traces").mkdir(parents=True, exist_ok=True)
    json.dump({"unit": u, "row": row, "tree": org.root.to_dict(messages=cfg.get("save_messages", True))},
              open(out / "traces" / f"{u['run_id']}.json", "w"), ensure_ascii=False, default=str)
    with _LOCK, open(out / "runs.jsonl", "a") as f:
        f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        _SPENT["usd"] += row.get("cost_usd") or 0.0
    return row


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    cfg = json.load(open(a.config))
    out = ROOT / cfg["out_dir"]
    done = set()
    if (out / "runs.jsonl").exists():
        done = {json.loads(l)["run_id"] for l in open(out / "runs.jsonl") if l.strip()}
    todo = [u for u in units(cfg) if u["run_id"] not in done]
    print(f"共 {len(units(cfg))} 个单元，已完成 {len(done)}，待运行 {len(todo)}")
    spent = sum(json.loads(l).get("cost_usd", 0) or 0 for l in open(out / "runs.jsonl")) \
        if (out / "runs.jsonl").exists() else 0
    _SPENT["usd"] = spent
    budget = cfg.get("budget_usd")
    if budget and spent >= budget:
        print(f"已花费 ${spent:.2f}，达到预算上限 ${budget}，停止。")
        return
    if a.dry:
        for u in todo[:20]:
            print(u)
        return
    out.mkdir(parents=True, exist_ok=True)
    json.dump(cfg, open(out / "config.json", "w"), ensure_ascii=False, indent=2)
    with cf.ThreadPoolExecutor(max_workers=cfg.get("workers", 4)) as ex:
        futs = {ex.submit(run_unit, cfg, u, out): u for u in todo}
        for i, f in enumerate(cf.as_completed(futs), 1):
            u = futs[f]
            try:
                r = f.result()
                if r is None:
                    continue
                print(f"[{i}/{len(todo)}] {r['family']} n={u['span']} L={u['depth']} {u['agent']} {u['verify']} "
                      f"r{u['rep']}: quality={r['quality']:.2f} tokens={r['total_tokens']} "
                      f"${r.get('cost_usd', 0):.3f}"
                      + (" ERROR" if r["error"] else ""), flush=True)
            except Exception as e:
                print(f"[{i}/{len(todo)}] 失败 {u}: {e}", flush=True)
    if _STOP["reason"]:
        print("已停止：" + _STOP["reason"] + "。充值后重新运行同一命令即可续跑。")
    if cfg.get("budget_usd"):
        print(f"本配置累计花费 ${_SPENT['usd']:.2f} / 预算 ${cfg['budget_usd']}")


if __name__ == "__main__":
    main()
