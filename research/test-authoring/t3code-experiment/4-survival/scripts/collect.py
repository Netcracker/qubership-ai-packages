#!/usr/bin/env python3
"""collect.py: results/final + verdicts + stub table -> runs.csv (one row per run) and verdicts.csv (one row per broken test)."""
import csv
from lib import *
H=json.loads((O/"results/harness.json").read_text()); T=json.loads((O/"data/stub_classes.json").read_text()); key=json.loads((O/"results/case_key.json").read_text()); V={}; rows=[]
for f in sorted((O/"results/verdicts").glob("main_*.json")):
    for v in json.loads(f.read_text()):
        k=key[v["case"]]; V[(k["run"],k["h"],tuple(k["tests"][int(v["test"][1:])-1]))]=v; rows.append([v["case"],v["test"],k["run"],k["h"],v["cause"],v["confidence"],v["commit"],v["why"],int(H[v["case"]+" "+v["test"]]["setup"])])
V2={}
for f in sorted((O/"results/verdicts").glob("second_*.json")):
    for v in json.loads(f.read_text()): V2[(v["case"],v["test"])]=v
for r in rows: s=V2.get((r[0],r[1])); r+=[s["cause"],s["why"]] if s else ["",""]
with open(O/"verdicts.csv","w",newline="") as g: w=csv.writer(g); w.writerow("case test run days cause confidence commit why ready_setup second_cause second_why".split()); w.writerows(sorted(rows,key=str))
CA=["internals_only","intended_behavior_change","regression_or_real_bug","harness_or_overlay_artifact","ambiguous"]
KS=["own_service","external_wrapper","process_value","external","same_stub"]; out=[]
RE=re.compile(r"\b(?:git|harness)\.\w+\.mock(?:Return|Impl)\w*\(")
for r in map(json.loads,(O/"results/runs.jsonl").read_text().splitlines()):
    d=json.loads((O/f"results/final/{r['run']}.json").read_text()); x={k:r[k] for k in("run","slot","pr","model","arm","rep")}
    x.update(lines_added=d["added"],lines_deleted=d["deleted"],new_tests=d["new_tests"],fails_before=int(bool(d["base"]["red"] or d["base"]["load_errors"])),stub_ready=d["ready"])
    st=dict.fromkeys(KS,0)
    for s,_,kind,_,tgt in d["doubles"]: st[T[f"{kind} {tgt}"]]+=s
    x.update({"stub_"+k:st[k] for k in KS})
    ls=[l for k in d["test_files"] for l in (O/f"results/raw/{r['run']}/files/{k}.diff").read_text().split("\n")]
    x["own_stub_reconfigured"]=sum(len(RE.findall(l))*(1 if l[:1]=="+" else -1) for l in ls)
    for h in("7","14"):
        b={(i["file"],i["name"]) for i in d["d"+h]["broken"]}; x["broken"+h]=len(b)
        if h=="14":
            c=[V[(r["run"],h,k)]["cause"] for k in b]
            for a in CA: x[a+"14"]=c.count(a)
            j=[V2[q] for k in b if (q:=(V[(r["run"],h,k)]["case"],V[(r["run"],h,k)]["test"])) in V2]
            x["second_judged14"]=int(len(j)==len(b)>0); x["second_internals14"]=sum(q["cause"]=="internals_only" for q in j)
            x["internals_ready_setup14"]=sum(V[(r["run"],h,k)]["cause"]=="internals_only" and H[V[(r["run"],h,k)]["case"]+" "+V[(r["run"],h,k)]["test"]]["setup"] for k in b)
    out.append(x)
with open(O/"runs.csv","w",newline="") as g: w=csv.DictWriter(g,out[0]); w.writeheader(); w.writerows(out)
print(len(out),"runs",len(rows),"verdicts")
