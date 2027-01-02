#!/usr/bin/env python3
"""prepare.py: build arm R1, fix the sample (data/sets.json) and list the tests of each set (data/tests.csv). No model, no review."""
import csv, json, random, re
from pathlib import Path
O=Path(__file__).resolve().parent.parent; ST=Path("/home/t3/research/2026-12-29-test-survival")
plan=Path("/home/t3/research/briefs/2026-12-30-final-review-internals.md").read_text()
block=re.search(r"(?m)^> ### Item 3b.*?(?=\n\n)",plan,re.S)[0]
block="\n".join(re.sub(r"^> ?","",l) for l in block.split("\n"))+"\n\n"
s=(O/"skills/R0/final-review/SKILL.md").read_text(); assert s.count("\n### Item 4")==1
(O/"skills/R1/final-review/SKILL.md").write_text(s.replace("\n### Item 4","\n"+block+"### Item 4"))
runs=[r for r in csv.DictReader(open(ST/"runs.csv")) if r["rep"]=="1"]; order={x["slot"]:x for x in json.loads((ST/"data/order.json").read_text())}
get={(r["slot"],r["model"],r["arm"]):r for r in runs}; slots=sorted({r["slot"] for r in runs})
sets=[]; prev="neon"  # the first set with a free choice after nothing would be opus
for s in slots:
    for arm in "CBN":
        q=[m for m in("opus","neon") if int(get[s,m,arm]["internals_only14"])>0]
        if q: break
    else: continue
    m=q[0] if len(q)==1 else ("neon" if prev=="opus" else "opus"); prev=m
    sets.append(dict(set=f"{s}-{m}-{arm}",kind="broken",slot=s,model=m,arm=arm,run=get[s,m,arm]["run"]))
quiet=[s for s in slots if all(r["broken7"]==r["broken14"]=="0" for r in runs if r["slot"]==s)]
for i,s in enumerate(random.Random(20261230).sample(quiet,len(sets))):
    m=("opus","neon")[i%2]; sets.append(dict(set=f"{s}-{m}-C",kind="quiet",slot=s,model=m,arm="C",run=get[s,m,"C"]["run"]))
key=json.loads((ST/"results/case_key.json").read_text()); cause={}
for v in csv.DictReader(open(ST/"verdicts.csv")): cause[(v["run"],*key[v["case"]]["tests"][int(v["test"][1:])-1])]=v
rows=[]
for x in sets:
    x["pr"]=order[x["slot"]]["pr"]; f=json.loads((ST/f"results/final/{x['run']}.json").read_text()); brk={(b["file"],b["name"]) for b in f["d14"]["broken"]}
    x["tests"]=len(f["new_names"]); x["broken"]=len(brk); x["internals"]=0
    for i,(p,n) in enumerate(f["new_names"],1):
        v=cause.get((x["run"],p,n)); c=v["cause"] if v else ""; assert bool(v)==((p,n) in brk),(x,n); x["internals"]+=c=="internals_only"
        rows.append(dict(set=x["set"],test=f"T{i}",file=p,name=n,broken14=int((p,n) in brk),cause=c))
json.dump(sets,open(O/"data/sets.json","w"),indent=1)
w=csv.DictWriter(open(O/"data/tests.csv","w"),rows[0]); w.writeheader(); w.writerows(rows)
print("quiet pool",len(quiet)); [print(*x.values()) for x in sets]
