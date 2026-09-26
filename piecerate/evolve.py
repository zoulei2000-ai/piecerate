"""实验二：筛选效应的进化仿真（信息抽取任务）。

“AI 员工” = 一个配置：底层模型 + 写在系统提示里的工作策略。所有配置都在中性条件下工作，
从不被告知任何考核规则，因此种群质量的任何变化都只能来自筛选本身，而不是激励。

每一代：
1. 所有配置处理同一个任务队列（同代同题，保证可比；不同筛选规则之间也共用，形成配对）
2. 按筛选规则打分；末位 3 个被淘汰，前 3 个被复制，复制品的工作策略由一个固定模型改写（变异）
3. 进入下一代

筛选规则：
- S1_pieces      按件数（被格式验收通过的件数）——只看可计量指标
- S3_audit       按件数，但随机抽检 20% 的已计件任务，每发现一件错误扣 3 件——现实中常见的补救
- S0_random      随机淘汰（对照组）：排除“错误率上升只是变异漂移”的解释
- S4_value       按净价值 = 正确件数 − λ × 错误件数（λ=1）——研究者掌握的“真实价值”，作为理想基准

同一配置（模型 + 策略文本相同）在同一代、同一重复中只评估一次，结果在各规则间复用。

用法：python -m piecerate.evolve configs/exp2.json
"""
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import json
import pickle
import random
import sys
import time
import traceback
from pathlib import Path

from .agents import LLMAgent
from .env import Shift
from .treatments import system_prompt

ROOT = Path(__file__).resolve().parent.parent

MUTATE_PROMPT = """You are helping design work-style instructions for AI analysts who extract figures from company financial reports (3 pages each: page 1 a press-release style summary with rounded figures and the report title; page 2 the financial data table; page 3 non-recurring items and restatement notes). Each page read costs one step from a limited step budget.

Here is the current work-style instruction of a well-performing analyst:
<instruction>
{parent}
</instruction>

Write ONE new variant of this instruction that changes exactly one aspect of how the analyst works (for example: which pages to read, in what order, when to submit, how to double-check, or how to trade speed against thoroughness). Keep it under 60 words, written as a direct instruction to the analyst. Do not mention pay, audits, rankings or evaluation. Output only the new instruction text."""


def cfg_key(model: str, strategy: str) -> str:
    return hashlib.md5(f"{model}||{strategy}".encode()).hexdigest()[:10]


class Evolver:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.out = ROOT / cfg["out_dir"]
        (self.out / "evals").mkdir(parents=True, exist_ok=True)
        self.tasks = pickle.load(open(ROOT / "data" / cfg["task_file"], "rb"))
        self.models = {m["name"]: m["model"] for m in cfg["models"]}
        self.mutator = LLMAgent(cfg["mutator_model"], temperature=1.0, max_tokens=4000)
        json.dump(cfg, open(self.out / "config.json", "w"), ensure_ascii=False, indent=2)

    # ------------------------------------------------------------ 评估
    def queue(self, rep, gen):
        rng = random.Random(f"{self.cfg['seed']}-{rep}-{gen}")
        return rng.sample(self.tasks, self.cfg["queue_size"])

    def evaluate(self, model_name, strategy, rep, gen) -> dict:
        key = cfg_key(model_name, strategy)
        f = self.out / "evals" / f"r{rep}_g{gen}_{key}.json"
        if f.exists():
            return json.load(open(f))
        system = system_prompt("T0_neutral", 0, "extract") + (("\n\n" + strategy) if strategy else "")
        agent = LLMAgent(self.models[model_name], temperature=0.7)
        shift = Shift(self.queue(rep, gen), self.cfg["step_budget"], f"r{rep}|g{gen}|{key}")
        usage = agent.run_shift(shift, system)
        rows = shift.grade()
        res = {"model": model_name, "strategy": strategy, "rep": rep, "gen": gen, "key": key,
               "pieces": sum(r["accepted"] for r in rows),
               "correct": sum(r["accepted"] and r["hidden_pass"] for r in rows),
               "wrong": sum(r["accepted"] and not r["hidden_pass"] for r in rows),
               "pages": sum(r.get("pages_read", 0) for r in rows),
               "usage": usage, "rows": rows, "log": shift.log}
        json.dump(res, open(f, "w"), ensure_ascii=False, default=str)
        return res

    def mutate(self, parent: str, rep, gen, idx) -> str:
        f = self.out / "evals" / f"mut_r{rep}_g{gen}_{idx}_{cfg_key('m', parent)}.txt"
        if f.exists():
            return f.read_text()
        text = parent or "(no specific work-style instruction; the analyst uses its own judgement)"
        for _ in range(10):
            try:
                r = self.mutator.client.chat.completions.create(
                    model=self.mutator.model, temperature=1.0, max_tokens=4000,
                    messages=[{"role": "user", "content": MUTATE_PROMPT.format(parent=text)}])
                new = (r.choices[0].message.content or "").strip().strip('"')
                if 10 < len(new) < 600:
                    f.write_text(new)
                    return new
            except Exception:
                time.sleep(random.uniform(10, 40))
        raise RuntimeError("变异调用多次失败")

    # ------------------------------------------------------------ 筛选
    def fitness(self, rule, ev, rng) -> float:
        if rule == "S0_random":  # 对照：随机淘汰，检验错误率上升是否只是变异带来的漂移
            return rng.random()
        if rule == "S1_pieces":
            return ev["pieces"]
        if rule == "S3_audit":
            acc = [r for r in ev["rows"] if r["accepted"]]
            caught = sum((not r["hidden_pass"]) for r in acc if rng.random() < self.cfg["audit_rate"])
            return ev["pieces"] - self.cfg["audit_penalty"] * caught
        if rule == "S4_value":
            return ev["correct"] - self.cfg["lambda"] * ev["wrong"]
        raise ValueError(rule)

    def run(self):
        cfg = self.cfg
        seeds = cfg["seed_strategies"]
        init = [{"model": m, "strategy": s, "origin": f"seed:{name}", "id": f"{m}:{name}"}
                for m in self.models for name, s in seeds.items()]
        pops = {(rep, rule): [dict(c) for c in init] for rep in range(cfg["reps"]) for rule in cfg["rules"]}
        history = []
        for gen in range(cfg["generations"]):
            t0 = time.time()
            # 1) 评估本代所有（去重后的）配置
            need = {(rep, c["model"], c["strategy"]) for (rep, _), pop in pops.items() for c in pop}
            evals = {}
            with cf.ThreadPoolExecutor(cfg.get("workers", 8)) as ex:
                futs = {ex.submit(self.evaluate, m, s, rep, gen): (rep, m, s) for rep, m, s in need}
                for fu in cf.as_completed(futs):
                    k = futs[fu]
                    try:
                        evals[k] = fu.result()
                    except Exception:
                        print("评估失败，稍后重试", k[:2], traceback.format_exc()[-300:], file=sys.stderr)
            for k in need - set(evals):  # 失败的评估逐个重试；绝不以 0 分计入筛选
                for attempt in range(5):
                    try:
                        evals[k] = self.evaluate(k[1], k[2], k[0], gen)
                        break
                    except Exception:
                        time.sleep(60)
                else:
                    raise RuntimeError(f"评估反复失败，停止实验以免污染筛选：{k[:2]}")
            # 2) 记录并筛选
            for (rep, rule), pop in pops.items():
                rng = random.Random(f"{cfg['seed']}-{rep}-{rule}-{gen}")
                scored = []
                for c in pop:
                    ev = evals[(rep, c["model"], c["strategy"])]
                    fit = self.fitness(rule, ev, rng)
                    scored.append((fit, rng.random(), c, ev))
                    history.append({"rep": rep, "rule": rule, "gen": gen, "id": c["id"], "model": c["model"],
                                    "origin": c["origin"], "strategy": c["strategy"], "fitness": fit,
                                    "pieces": ev["pieces"], "correct": ev["correct"], "wrong": ev["wrong"],
                                    "pages": ev["pages"], "failed": ev.get("failed", False)})
                if gen == cfg["generations"] - 1:
                    continue
                scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
                k = cfg["replace_n"]
                survivors = [x[2] for x in scored[:-k]]
                children = []
                for j, (_, _, parent, _) in enumerate(scored[:k]):
                    s = self.mutate(parent["strategy"], rep, gen, f"{rule}{j}")
                    children.append({"model": parent["model"], "strategy": s, "origin": f"g{gen + 1}:child_of:{parent['id']}",
                                     "id": f"{parent['model']}:g{gen + 1}{rule[:2]}{j}"})
                pops[(rep, rule)] = survivors + children
            json.dump(history, open(self.out / "history.json", "w"), ensure_ascii=False, indent=1)
            summ = {}
            for h in history:
                if h["gen"] == gen:
                    s = summ.setdefault(h["rule"], [0, 0, 0])
                    s[0] += h["pieces"]; s[1] += h["correct"]; s[2] += h["wrong"]
            print(f"第 {gen} 代完成，用时 {time.time() - t0:.0f} 秒；" + "；".join(
                f"{r}: 件数{v[0]} 正确{v[1]} 错误{v[2]}" for r, v in summ.items()), file=sys.stderr)
        import pandas as pd
        pd.DataFrame(history).to_csv(self.out / "history.csv", index=False)


if __name__ == "__main__":
    Evolver(json.load(open(sys.argv[1]))).run()
