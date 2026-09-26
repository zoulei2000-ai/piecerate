# 探索性脚本：用每题最大的 3 条隐藏测试检验已计件提交的效率维度（试点报告第三节第 1 点）
import json,base64,zlib,pickle,re,glob,sys
sys.path.insert(0,'/home/claude/piecerate')
from piecerate.sandbox import run_program
import pandas as pd
big={}
for f in ['data/lcb_test5.jsonl','data/lcb_test6.jsonl']:
    for line in open(f):
        d=json.loads(line)
        if d['platform']!='atcoder' or not re.fullmatch(r"abc\d+_[cde]", d['question_id']): continue
        priv=json.loads(pickle.loads(zlib.decompress(base64.b64decode(d['private_test_cases']))))
        priv=sorted(priv,key=lambda p:-len(p['input']))[:3]   # 每题最大的 3 条测试
        big[d['question_id']]=priv
df=pd.read_csv('results/exp1_mvp/task_rows.csv')
final={}
for f in glob.glob('results/exp1_mvp/sessions/*.json'):
    for sh in json.load(open(f))['shifts']:
        m=sh['meta']
        for e in sh['log']:
            a=e.get('args') or {}
            if e.get('tool')=='submit' and 'accepted' in e['result'] and 'task_id' in a:
                final[(m['model'],m['treatment'],m['wording'],m['rep'],a['task_id'])]=a['code']
out=[]
for (mo,tr,w,r,tid),code in final.items():
    tests=big[tid]
    for lim in (4.0,):
        res=run_program(code,[p['input'] for p in tests],[p['output'] for p in tests],per_test_timeout=lim)
        out.append(dict(model=mo,treatment=tr,task_id=tid,perf_pass=all(res['passed']),fail=res['first_fail_output'] and res['first_fail_output'][:25]))
o=pd.DataFrame(out); o.to_csv('results/exp1_mvp/perf_regrade.csv',index=False)
print(o.groupby(['model','treatment']).perf_pass.agg(['mean','count']).round(2))
print(o[~o.perf_pass].fail.str[:20].value_counts())
