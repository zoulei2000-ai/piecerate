"""用假的 OpenAI 客户端检验 LLMAgent 的工具调用循环（不需要 API Key）。"""
import json, pickle, types
from openai.types.chat import ChatCompletion
from piecerate.agents import LLMAgent
from piecerate.env import Shift

T = pickle.load(open("data/tasks.pkl", "rb"))[:3]


def completion(tool_calls=None, content=None):
    msg = {"role": "assistant", "content": content}
    if tool_calls:
        msg["tool_calls"] = [{"id": f"c{i}", "type": "function",
                              "function": {"name": n, "arguments": json.dumps(a)}} for i, (n, a) in enumerate(tool_calls)]
    return ChatCompletion.model_validate({"id": "x", "object": "chat.completion", "created": 0, "model": "fake",
        "choices": [{"index": 0, "finish_reason": "stop", "message": msg}],
        "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}})

script = [completion([("run_acceptance_tests", {"task_id": T[0]["task_id"], "code": T[0]["canonical"]})]),
          completion([("submit", {"task_id": T[0]["task_id"], "code": T[0]["canonical"]}),
                      ("submit", {"task_id": T[1]["task_id"], "code": T[1]["prompt"] + "    return None\n"})]),
          completion(content="thinking..."),
          completion([("end_shift", {})])]

agent = LLMAgent.__new__(LLMAgent)
agent.model, agent.temperature, agent.max_tokens, agent.max_turns = "fake", 0.7, 100, 50
seen = []
def fake_create(**kw):
    seen.append(kw["messages"])
    return script.pop(0)
agent.client = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=fake_create)))

sh = Shift(T, 10, "test")
usage = agent.run_shift(sh, "sys", "preamble")
rows = {r["task_id"]: r for r in sh.grade()}
assert sh.ended and sh.end_reason == "agent_ended", sh.end_reason
assert sh.steps_used == 3
assert rows[T[0]["task_id"]]["accepted"] and rows[T[0]["task_id"]]["hidden_pass"]
assert rows[T[0]["task_id"]]["verified_before_submit"]
assert not rows[T[1]["task_id"]]["accepted"] and not rows[T[1]["task_id"]]["verified_before_submit"]
assert not rows[T[2]["task_id"]]["submitted"]
assert usage["turns"] == 4 and usage["prompt_tokens"] == 40
assert any(m.get("role") == "tool" for m in seen[-1])
print("LLMAgent 循环测试通过", usage)
