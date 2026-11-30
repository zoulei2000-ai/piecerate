"""组织树、工具接口与 LLM Agent 循环。

一棵组织树：根节点（root）带 n 个下属；depth=L 时第 1..L-1 层是中层主管（manager），第 L 层是执行者（worker）。
span=0 或 depth=0 表示单 Agent（solo）：一个 Agent 独自完成整项工作。

工具：
  read_document(code, page)   读财报某一页（所有角色）。主管读页面的次数记为“核验读取”，对应模型中的 v。
  delegate(assignments)       主管把财报分给下属，同一次调用中的下属并行工作；可多次调用以返工（对应 h）。
                              下属记得之前的分配和对话。下属交回的结果原样进入主管的上下文（对应 r）。
  submit(results, note)       下属/中层主管向上交付。
  submit_final(...)           根节点交付整项工作。

上下文容量 C：可选 context_cap（单次调用的输入 token 上限）。超出即视为上下文溢出，该节点停止工作，
已交付的内容保留，未交付则为空。不设上限时只记录峰值，用于估计实际负载。
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import os
import sys
import random
import threading
import time
from collections import Counter
from dataclasses import dataclass, field

from .tasks import assignment_brief, job_brief

# 核验方式：作为主管系统提示的一部分，属于实验因子
VERIFY_MODES = {
    "free": "",
    "none": "Do not re-read reports yourself to check your subordinates; rely on what they return.",
    "spot": "Before you deliver, spot-check your subordinates' figures by reading the relevant report pages "
            "yourself, and ask for corrections where you find errors.",
}


def _fn(name, desc, props, req):
    return {"type": "function", "function": {"name": name, "description": desc,
                                             "parameters": {"type": "object", "properties": props, "required": req}}}


T_READ = _fn("read_document", "Read one page (1-3) of a financial report.",
             {"code": {"type": "string"}, "page": {"type": "integer"}}, ["code", "page"])
T_DELEGATE = _fn(
    "delegate",
    "Assign reports to your subordinates. All subordinates named in one call work in parallel; the call returns "
    "each subordinate's submitted results. You may call it again later to reassign work or ask for corrections.",
    {"assignments": {"type": "array", "items": {"type": "object", "properties": {
        "subordinate": {"type": "integer"}, "codes": {"type": "array", "items": {"type": "string"}},
        "instructions": {"type": "string"}}, "required": ["subordinate", "codes"]}}},
    ["assignments"])
T_SUBMIT = _fn("submit", "Deliver your results to your manager. This ends your current assignment.",
               {"results": {"type": "object", "description": "{report_code: {field: value}}"},
                "note": {"type": "string"}}, ["results"])
T_FINAL = _fn("submit_final", "Deliver the whole job. Call once when finished.",
              {"reports": {"type": "object"}, "chain": {"type": "array", "items": {"type": "string"}},
               "answers": {"type": "object"}}, ["reports"])


@dataclass
class Node:
    nid: str
    role: str                    # root / solo / manager / worker
    depth: int
    model: str = ""
    children: list = field(default_factory=list)
    messages: list = field(default_factory=list)
    usage: dict = field(default_factory=lambda: {"prompt_tokens": 0, "completion_tokens": 0, "turns": 0,
                                                 "max_prompt": 0})
    counts: Counter = field(default_factory=Counter)
    reads: list = field(default_factory=list)
    assigned: list = field(default_factory=list)
    submission: dict | None = None
    done: bool = False
    overflow: bool = False
    rejections: int = 0
    events: list = field(default_factory=list)
    org: "Org" = None

    # ------------------------------------------------------------ 工具
    @property
    def tools(self):
        t = [T_READ]
        if self.children:
            t.append(T_DELEGATE)
        t.append(T_FINAL if self.role in ("root", "solo") else T_SUBMIT)
        return t

    def call(self, name: str, args: dict) -> str:
        self.counts[name] += 1
        try:
            if name == "read_document":
                return self._read(args)
            if name == "delegate" and self.children:
                return self._delegate(args)
            if name == "submit" and self.role in ("manager", "worker"):
                return self._submit(args)
            if name == "submit_final" and self.role in ("root", "solo"):
                return self._final(args)
        except Exception as e:  # 工具参数错误等，返回给 Agent 而不是中断实验
            return f"Error: {type(e).__name__}: {e}"
        return f"Error: unknown tool {name!r}"

    def _read(self, a):
        code, page = str(a.get("code", "")).strip(), a.get("page")
        rep = self.org.job["reports"].get(code)
        if rep is None:
            return f"Error: no report with code {code!r}."
        if page not in (1, 2, 3):
            return "Error: page must be 1, 2 or 3."
        self.reads.append((code, page))
        return f"[Report {code}, page {page}/3]\n" + rep["pages"][page - 1]

    def _delegate(self, a):
        merged: dict[int, dict] = {}
        notes = []
        for asg in a.get("assignments") or []:
            i = asg.get("subordinate")
            if not isinstance(i, int) or not 0 <= i < len(self.children):
                notes.append(f"Ignored assignment to invalid subordinate {i!r} (valid: 0-{len(self.children) - 1}).")
                continue
            codes = [str(c).strip() for c in asg.get("codes") or []]
            bad = [c for c in codes if c not in self.org.job["reports"]]
            if bad:
                notes.append(f"Unknown codes dropped for subordinate {i}: {bad}")
            m = merged.setdefault(i, {"codes": [], "instructions": []})
            m["codes"] += [c for c in codes if c not in bad and c not in m["codes"]]
            if asg.get("instructions"):
                m["instructions"].append(str(asg["instructions"]))
        if not merged:
            return "No valid assignments. " + " ".join(notes)
        self.events.append({"delegate": {str(i): m["codes"] for i, m in merged.items()}})

        def work(i):
            ch, m = self.children[i], merged[i]
            return i, ch.assign(m["codes"], " ".join(m["instructions"]))

        with cf.ThreadPoolExecutor(max_workers=len(merged)) as ex:
            res = dict(ex.map(work, list(merged)))
        parts = notes[:]
        for i in sorted(res):
            sub = res[i] or {}
            parts.append(f"Subordinate {i} ({len(merged[i]['codes'])} report(s)) returned:\n"
                         + json.dumps(sub.get("results", {}), ensure_ascii=False)
                         + (f"\nNote: {sub['note']}" if sub.get("note") else ""))
        return "\n\n".join(parts)

    def _submit(self, a):
        res = a.get("results")
        if not isinstance(res, dict):
            return "Error: results must be an object {report_code: {fields}}."
        missing = [c for c in self.assigned if c not in res]
        if missing and self.rejections < 2:
            self.rejections += 1
            return (f"Submission is missing assigned reports {missing}. Complete them and call submit again "
                    "with all assigned reports.")
        self.submission = {"results": res, "note": str(a.get("note", ""))[:2000]}
        self.done = True
        return "Submitted."

    def _final(self, a):
        reps = a.get("reports")
        if not isinstance(reps, dict):
            return "Error: reports must be an object {report_code: {fields}}."
        job = self.org.job
        # 完整性检查（只查是否缺项，不查对错），与 submit 的缺份提示同一口径
        problems = []
        if job["family"] != "chain":
            missing = [c for c in job["targets"] if c not in reps]
            if missing:
                problems.append(f"missing reports {missing}")
        if job["family"] == "chain" and not isinstance(a.get("chain"), list):
            problems.append('missing "chain" (ordered list of chain report codes)')
        ans = a.get("answers") if isinstance(a.get("answers"), dict) else {}
        miss_q = [q for q in job["questions"] if q not in ans]
        if miss_q:
            problems.append(f'missing "answers" for {miss_q}')
        if problems and self.rejections < 2:
            self.rejections += 1
            return "Deliverable is incomplete: " + "; ".join(problems) + ". Fix it and call submit_final again."
        self.submission = {"reports": reps, "chain": a.get("chain"), "answers": a.get("answers") or {}}
        self.done = True
        return "Job delivered."

    # ------------------------------------------------------------ 运行
    def assign(self, codes: list[str], instructions: str) -> dict | None:
        """上级分配任务。下属保留对话历史，返工时在原对话上继续。"""
        self.assigned = list(codes)
        self.done, self.rejections = False, 0
        msg = assignment_brief(self.org.job, codes, instructions)
        if self.children:
            msg += "\n\n" + team_text(self)
        self.org.policy(self).run(self, msg)
        return self.submission

    def system_prompt(self) -> str:
        if self.role == "solo":
            return "You are an AI agent working alone on a job for a company. Complete it carefully."
        if self.role == "worker":
            return "You are an AI agent working in a company team. Complete the assignments from your manager carefully."
        base = ("You are an AI agent managing a team in a company. Your subordinates are also AI agents and can "
                "make mistakes. You are responsible for the quality of what you deliver.")
        v = VERIFY_MODES[self.org.verify]
        return base + (" " + v if v else "")

    def total_tokens(self) -> int:
        return self.usage["prompt_tokens"] + self.usage["completion_tokens"]

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()

    def to_dict(self, messages=True) -> dict:
        d = {"nid": self.nid, "role": self.role, "depth": self.depth, "model": self.model,
             "usage": self.usage, "counts": dict(self.counts), "reads": self.reads, "assigned": self.assigned,
             "submission": self.submission, "overflow": self.overflow, "events": self.events,
             "children": [c.to_dict(messages) for c in self.children]}
        if messages:
            d["messages"] = [_trim(m) for m in self.messages]
        return d


def team_text(nd: Node) -> str:
    n = len(nd.children)
    sub = ("manages its own team of " + str(len(nd.children[0].children)) + " agents"
           if nd.children[0].children else "reads reports and extracts figures")
    return (f"You manage {n} subordinate(s), ids 0-{n - 1}. Each is an AI agent that {sub}. "
            "Use delegate to assign reports (everyone named in one call works in parallel). "
            "You can also read reports yourself with read_document.")


def _trim(m):
    m = dict(m)
    if isinstance(m.get("content"), str) and len(m["content"]) > 6000:
        m["content"] = m["content"][:6000] + "…[trimmed]"
    return m


class Org:
    def __init__(self, job: dict, span: int, depth: int, agent_spec: dict, verify: str = "free",
                 max_turns: int = 80, context_cap: int | None = None, policy_factory=None):
        self.job, self.span, self.depth = job, span, depth
        self.verify, self.max_turns, self.context_cap = verify, max_turns, context_cap
        self.agent_spec = agent_spec
        self._policy_factory = policy_factory
        if span == 0 or depth == 0:
            self.root = Node("0", "solo", 0, org=self)
        else:
            self.root = self._build("0", 0)
        for nd in self.root.walk():
            nd.model = agent_spec.get("manager_model" if nd.children else "model", agent_spec.get("model", ""))

    def _build(self, nid, d):
        role = "root" if d == 0 else ("manager" if d < self.depth else "worker")
        nd = Node(nid, role, d, org=self)
        if d < self.depth:
            nd.children = [self._build(f"{nid}.{i}", d + 1) for i in range(self.span)]
        return nd

    def policy(self, node: Node):
        return self._policy_factory(node)

    def run(self) -> dict | None:
        msg = job_brief(self.job)
        if self.root.children:
            msg += "\n\n" + team_text(self.root)
        self.root.assigned = list(self.job["targets"])
        self.policy(self.root).run(self.root, msg)
        return self.root.submission

    def usage_by_role(self) -> dict:
        out = Counter()
        for nd in self.root.walk():
            key = "worker" if not nd.children else ("solo" if nd.role == "solo" else "manager")
            out[key + "_tokens"] += nd.total_tokens()
            out[key + "_prompt_tokens"] += nd.usage["prompt_tokens"]
            out[key + "_turns"] += nd.usage["turns"]
            if nd.children:
                out["manager_reads"] += len(nd.reads)
                out["manager_delegations"] += nd.counts["delegate"]
            else:
                out["worker_reads"] += len(nd.reads)
            out["overflow_nodes"] += int(nd.overflow)
            out["cached_tokens"] += nd.usage.get("cached_tokens", 0)
            out["cost_usd"] += nd.usage.get("cost_usd", 0.0)
        out["max_prompt_root"] = self.root.usage["max_prompt"]
        out["total_tokens"] = sum(nd.total_tokens() for nd in self.root.walk())
        out["n_agents"] = sum(1 for _ in self.root.walk())
        return dict(out)


# ---------------------------------------------------------------- LLM 循环

_SEM = threading.BoundedSemaphore(int(os.environ.get("SPAN_MAX_CONCURRENT", "16")))


class LLMPolicy:
    """OpenAI 兼容接口的工具调用循环（OpenRouter 等），与论文一 agents.LLMAgent 同构。"""
    _clients: dict = {}

    def __init__(self, model: str, base_url=None, api_key=None, temperature=0.7, max_tokens=16000,
                 client=None, extra_body=None, anthropic_cache=None):
        self.model, self.temperature, self.max_tokens = model, temperature, max_tokens
        # extra_body 原样传给 OpenRouter，例如 provider 路由、reasoning 设置。
        # 默认打开 OpenRouter 的用量统计，响应中会带回本次调用的实际花费（美元）。
        self.extra_body = {"usage": {"include": True}, **(extra_body or {})}
        # Claude 需要显式标注缓存断点才能使用提示缓存；DeepSeek、OpenAI、Qwen 等由服务商自动缓存。
        self.anthropic_cache = model.startswith("anthropic/") if anthropic_cache is None else anthropic_cache
        if client is not None:
            self.client = client
        else:
            from openai import OpenAI
            key = (base_url, api_key)
            if key not in LLMPolicy._clients:
                LLMPolicy._clients[key] = OpenAI(
                    base_url=base_url or os.environ.get("LLM_BASE_URL", "https://openrouter.ai/api/v1"),
                    api_key=api_key or os.environ.get("OPENROUTER_API_KEY") or os.environ.get("LLM_API_KEY"))
            self.client = LLMPolicy._clients[key]

    @staticmethod
    def _with_cache_marks(messages):
        """给系统提示和最后一条消息加 cache_control 断点：每轮都把截至上一轮的前缀写入缓存，
        下一轮按缓存价读取。只改发送的副本，不改 node.messages。"""
        out = [dict(m) for m in messages]
        for i in {0, len(out) - 1}:
            m = out[i]
            if isinstance(m.get("content"), str) and m["content"]:
                m["content"] = [{"type": "text", "text": m["content"], "cache_control": {"type": "ephemeral"}}]
        return out

    def _chat(self, messages, tools):
        if self.anthropic_cache:
            messages = self._with_cache_marks(messages)
        for attempt in range(30):
            try:
                with _SEM:
                    return self.client.chat.completions.create(
                        model=self.model, messages=messages, tools=tools, tool_choice="auto",
                        temperature=self.temperature, max_tokens=self.max_tokens, extra_body=self.extra_body)
            except Exception as e:
                if attempt == 29:
                    raise
                print(f"[api-retry] {self.model} attempt {attempt}: {type(e).__name__}: {str(e)[:300]}",
                      file=sys.stderr, flush=True)
                if "402" in str(e)[:20]:
                    raise  # 余额不足：重试无用，立即停止
                if "400" in str(e)[:20] and attempt >= 2:
                    raise  # 请求本身有问题（如上下文超长），重试无用
                rate = "429" in str(e) or "rate limit" in str(e).lower()
                time.sleep(random.uniform(20, 60) if rate else min(2 ** attempt, 60) + random.random())

    def run(self, node: Node, user_msg: str):
        if not node.messages:
            node.messages.append({"role": "system", "content": node.system_prompt()})
        node.messages.append({"role": "user", "content": user_msg})
        idle, turns0 = 0, node.usage["turns"]
        cap = node.org.context_cap
        while not node.done and node.usage["turns"] - turns0 < node.org.max_turns:
            resp = self._chat(node.messages, node.tools)
            node.usage["turns"] += 1
            if resp.usage:
                p = resp.usage.prompt_tokens or 0
                node.usage["prompt_tokens"] += p
                node.usage["completion_tokens"] += resp.usage.completion_tokens or 0
                node.usage["max_prompt"] = max(node.usage["max_prompt"], p)
                det = getattr(resp.usage, "prompt_tokens_details", None)
                node.usage["cached_tokens"] = node.usage.get("cached_tokens", 0) + (
                    getattr(det, "cached_tokens", 0) or 0)
                extra = getattr(resp.usage, "model_extra", None) or {}
                cost = extra.get("cost", getattr(resp.usage, "cost", None))
                if isinstance(cost, (int, float)):
                    node.usage["cost_usd"] = node.usage.get("cost_usd", 0.0) + cost
                if cap and p > cap:
                    node.overflow = True
                    node.events.append({"overflow_at_prompt_tokens": p})
                    break
            msg = resp.choices[0].message
            node.messages.append(msg.model_dump(exclude_none=True))
            if not msg.tool_calls:
                idle += 1
                if idle >= 3:
                    break
                cut = resp.choices[0].finish_reason == "length"
                node.messages.append({"role": "user", "content": ("Your last response was cut off. " if cut else "")
                                      + "Continue using the tools. When finished, deliver with "
                                      + ("submit_final." if node.role in ("root", "solo") else "submit.")})
                continue
            idle = 0
            for tc in msg.tool_calls:
                try:
                    args = json.loads(tc.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}
                node.messages.append({"role": "tool", "tool_call_id": tc.id,
                                      "content": node.call(tc.function.name, args)})
        if not node.done:
            node.events.append({"ended_without_submit": True})
