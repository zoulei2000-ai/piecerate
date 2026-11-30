"""脚本 Agent：按理论模型的设定行动，参数人为给定。

用途只有两个：
1. 流水线自检：不调用 API 就能跑通组织树、委派、评分、日志全过程；
2. 参数还原测试：用已知的 λ、γ、α、η 生成数据，检验 analyze.py 能否把它们估计回来。
它产出的数据不能当作实验结果（与论文一 ScriptedAgent 的约定相同）。

行为设定（对应理论模型第 3 节）：
- 负载以“份财报”为单位。一个 Agent 承担负载 x 时，整块成功的概率为 exp(-λ x^γ)，按份数均摊到每份财报；
  出错的财报随机篡改一个数字字段。
- 主管的负载 = b + θ·n（同样以“份财报”为单位），b = 汇总题数 × q_load；主管整块失败时随机篡改交付物中的一项。
- 主管逐条转述下属结果时，每条以 δ(n) = exp(-(α + η·n)) 的概率保持不变（控制损失）。
- token：每轮调用把当前上下文全部计为输入，上下文随读页和收到的汇报增长。
"""
from __future__ import annotations

import math
import random

from .grading import compute_answers

NUMERIC = ["revenue", "net_profit_attr", "net_profit_deducted", "yoy_net_profit_pct"]


class ScriptedPolicy:
    def __init__(self, seed: int, lam=0.02, gamma=1.8, theta=0.3, q_load=1.0, alpha=0.0, eta=0.0,
                 page_tokens=700, record_tokens=120, base_tokens=900, completion_tokens=150, verify_fix=0.9,
                 sub_overhead_tokens=250, q_tokens=600, **_):
        self.rng = random.Random(seed)
        self.p = dict(lam=lam, gamma=gamma, theta=theta, q_load=q_load, alpha=alpha, eta=eta,
                      page_tokens=page_tokens, record_tokens=record_tokens, base_tokens=base_tokens,
                      completion_tokens=completion_tokens, verify_fix=verify_fix,
                      sub_overhead_tokens=sub_overhead_tokens, q_tokens=q_tokens)
        self.model = f"scripted(lam={lam},gamma={gamma},theta={theta},alpha={alpha},eta={eta})"

    # ------------------------------------------------------------ token 记账
    def _turn(self, node, add_ctx=0, completion=None):
        node._ctx = getattr(node, "_ctx", self.p["base_tokens"]) + add_ctx
        node.usage["turns"] += 1
        node.usage["prompt_tokens"] += node._ctx
        node.usage["completion_tokens"] += completion or self.p["completion_tokens"]
        node.usage["max_prompt"] = max(node.usage["max_prompt"], node._ctx)
        cap = node.org.context_cap
        if cap and node._ctx > cap:
            node.overflow = True
            node.events.append({"overflow_at_prompt_tokens": node._ctx})
            return False
        return True

    # ------------------------------------------------------------ 行为
    def _corrupt(self, rec: dict) -> dict:
        rec = dict(rec)
        k = self.rng.choice(NUMERIC)
        rec[k] = round(rec[k] * self.rng.choice([1.1, 0.9, 10, 0.1]) + 1000, 2)
        return rec

    def _extract(self, node, codes: list[str], load: float) -> dict | None:
        """读页并抽取；整块成功概率 exp(-λ load^γ) 均摊到每份。"""
        job = node.org.job
        per = math.exp(-self.p["lam"] * load ** self.p["gamma"] / max(len(codes), 1))
        out = {}
        for c in codes:
            for pg in (1, 2, 3):
                node.call("read_document", {"code": c, "page": pg})
                if not self._turn(node, self.p["page_tokens"]):
                    return None
            g = {k: v for k, v in job["reports"][c]["gold"].items()}
            out[c] = g if self.rng.random() < per else self._corrupt(g)
        return out

    @staticmethod
    def _load(node, n_codes):
        """负载以“份财报”为单位（与 analyze.py 的估计口径一致）。"""
        return float(n_codes)

    def _b(self, job):
        """不可拆分部分的负载：汇总题数 × 每题负载。"""
        return len([q for q in job["questions"] if q != "CHAIN_SUM"]) * self.p["q_load"]

    def run(self, node, user_msg: str):
        if node.children:
            return self._manage(node)
        codes = node.assigned
        load = self._load(node, len(codes)) + (self._b(node.org.job) if node.role == "solo" else 0.0)
        res = self._extract(node, codes, load)
        if res is None:
            return
        if node.role == "solo":
            self._deliver(node, res)
        else:
            self._turn(node, 0, self.p["record_tokens"] * len(res))
            node.call("submit", {"results": res})

    def _deliver(self, node, table: dict):
        """solo 或根节点交付：计算汇总题。根主管的负载为 b + θn，整块失败时篡改一项
        （solo 的风险已在抽取时按总负载 1 + b 计入）。"""
        job = node.org.job
        ok = True
        if node.role == "root":
            load = self._b(job) + self.p["theta"] * len(node.children)
            ok = self.rng.random() < math.exp(-self.p["lam"] * load ** self.p["gamma"])
        chain = self._follow(table, job["start"]) if job["family"] == "chain" else None
        answers = compute_answers(table, job["questions"], chain)
        for _ in [q for q in job["questions"] if q != "CHAIN_SUM"]:  # 每道汇总题一轮推理
            if not self._turn(node, self.p["q_tokens"]):
                return
        if not ok and table:
            c = self.rng.choice(list(table))
            table = dict(table, **{c: self._corrupt(table[c])})
        if not self._turn(node, 0, self.p["record_tokens"] * len(table)):
            return
        node.call("submit_final", {"reports": table, "chain": chain, "answers": answers})

    @staticmethod
    def _follow(table, start):
        chain, c = [], start
        while c and c in table and c not in chain:
            chain.append(c)
            c = table[c].get("related_party_code")
        return chain

    def _manage(self, node):
        job = node.org.job
        n = len(node.children)
        if job["family"] == "chain" and node.role == "root":
            return self._manage_chain(node)
        codes = list(node.assigned)
        groups = {i: codes[i::n] for i in range(n) if codes[i::n]}
        if not self._turn(node, 0):
            return
        node.call("delegate", {"assignments": [{"subordinate": i, "codes": g} for i, g in groups.items()]})
        delta = math.exp(-(self.p["alpha"] + self.p["eta"] * n))
        table = {}
        for i in groups:
            sub = (node.children[i].submission or {}).get("results", {})
            for c, rec in sub.items():
                table[c] = rec if self.rng.random() < delta else self._corrupt(rec)
        # 收到的汇报：逐条记录 + 每个下属的固定开销（分配说明、回执、备注），后者对应模型中的 θ
        if not self._turn(node, self.p["record_tokens"] * len(table) + self.p["sub_overhead_tokens"] * len(groups)):
            return
        if node.org.verify == "spot":
            gold = {c: job["reports"][c]["gold"] for c in table}
            for c in list(table):
                node.call("read_document", {"code": c, "page": 2})
                if not self._turn(node, self.p["page_tokens"]):
                    return
                if table[c] != gold[c] and self.rng.random() < self.p["verify_fix"]:
                    table[c] = gold[c]
        if node.role == "root":
            self._deliver(node, table)
        else:
            self._turn(node, 0, self.p["record_tokens"] * len(table))
            node.call("submit", {"results": table})

    def _manage_chain(self, node):
        """链式任务：一次只能委派一份，拿到关联方后再委派下一份。"""
        job = node.org.job
        n = len(node.children)
        table, c, k = {}, job["start"], 0
        while c and c not in table:
            if not self._turn(node, 0):
                return
            node.call("delegate", {"assignments": [{"subordinate": k % n, "codes": [c]}]})
            rec = ((node.children[k % n].submission or {}).get("results") or {}).get(c)
            if not self._turn(node, self.p["record_tokens"] + self.p["sub_overhead_tokens"]):
                return
            if not isinstance(rec, dict):
                break
            table[c] = rec
            c, k = rec.get("related_party_code"), k + 1
        self._deliver(node, table)
