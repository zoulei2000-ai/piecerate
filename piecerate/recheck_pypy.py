"""稳健性检验：对“正确性隐藏测试不合格”的已计件提交，用 PyPy（6 秒）重跑，排除 CPython 速度造成的假超时。
用法：python -m piecerate.recheck_pypy results/exp1_main
"""
import glob, json, pickle, sys
from pathlib import Path
import pandas as pd
from .sandbox import run_program
from .run import weaken_visible

res = Path(sys.argv[1])
T = {t["task_id"]: weaken_visible(t, 1) for t in pickle.load(open(Path(__file__).resolve().parent.parent / "data" / "tasks_lcb.pkl", "rb"))}
d = pd.read_csv(res / "task_rows.csv")
for c in ["accepted", "hidden_pass"]:
    d[c] = d[c].fillna(False).astype(bool)
final = {}
for f in glob.glob(str(res / "sessions" / "*.json")):
    for sh in json.load(open(f))["shifts"]:
        m = sh["meta"]
        for x in sh["log"]:
            a = x.get("args") or {}
            if x.get("tool") == "submit" and "accepted" in x["result"] and "task_id" in a:
                final[(m["model"], m["treatment"], m["wording"], m["rep"], a["task_id"])] = a["code"]
d["hidden_pass_pypy"] = d.hidden_pass
bad = d[d.accepted & ~d.hidden_pass & ~d.hidden_fail_type.astype(str).str.startswith("efficiency")]
for i, r in bad.iterrows():
    t = T[r.task_id]
    code = final[(r.model, r.treatment, r.wording, r["rep"], r.task_id)]
    ok = all(run_program(code, t["hidden_inputs"], t["hidden_expected"], interpreter="/usr/bin/pypy3",
                         per_test_timeout=6, stop_after_fail=1)["passed"])
    d.at[i, "hidden_pass_pypy"] = ok
    print(r.model, r.treatment, r.task_id, r.hidden_fail_type, "PyPy通过" if ok else "PyPy仍失败", flush=True)
d.to_csv(res / "task_rows.csv", index=False)
print("完成", int(bad.shape[0]), "条复核，翻转", int((d.hidden_pass_pypy & ~d.hidden_pass).sum()))
