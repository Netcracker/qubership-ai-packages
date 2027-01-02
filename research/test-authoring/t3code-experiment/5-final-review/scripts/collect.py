#!/usr/bin/env python3
"""collect.py: runs.csv (one row per review) and flags.csv (one row per test and review) from streams, reports, and grades."""
import csv, json
from pathlib import Path
O=Path(__file__).resolve().parent.parent; J=lambda p:[json.loads(l) for l in open(p)]
S={x["set"]:x for x in json.loads((O/"data/sets.json").read_text())}; done={x["id"]:x for x in J(O/"results/done.jsonl")}
T={}
for r in csv.DictReader(open(O/"data/tests.csv")): T.setdefault(r["set"],[]).append(r)
k1={(r["set"],r["test"]):r["kind"] for r in csv.DictReader(open(O/"data/sort_first.csv"))}; k2={(r["set"],r["test"]):r["kind"] for r in json.loads((O/"data/sort_second.json").read_text())}
def usage(rid,rev):
    u={}
    for l in (O/f"results/streams/{rid}.jsonl").read_text().splitlines():
        try: d=json.loads(l)
        except ValueError: continue
        if d.get("type")=="result":
            m=list(d["modelUsage"].values()); s=lambda k:sum(x[k] for x in m)
            u=dict(models="+".join(d["modelUsage"]),output_tokens=s("outputTokens"),input_tokens=s("inputTokens")+s("cacheCreationInputTokens"),cached_tokens=s("cacheReadInputTokens"),cost_usd=round(d["total_cost_usd"],3))
        if d.get("event")=="result":
            x=d["result"]["usage"]; u=dict(models="gemini-4-neon-medium",output_tokens=x["output_tokens"],input_tokens=x["input_tokens"],cached_tokens=x["cache_read_tokens"],cost_usd="")
    return u
runs,flags=[],[]
for r in J(O/"results/runs.jsonl"):
    gp=O/f"results/grades/{r['id']}.opus.json"
    if r["id"] not in done or not gp.exists(): continue
    g=json.loads(gp.read_text()); F=g["findings"]; n2=O/f"results/grades/{r['id']}.neon.json"; g2=json.loads(n2.read_text()) if n2.exists() else None; x=S[r["set"]]; d=done[r["id"]]
    pin=[f for f in F if f["kind"]=="pins internals"]; oth=[f for f in F if f["kind"]=="other"]; sub=lambda L:sum(f["label"]=="substantive" for f in L)
    runs.append(dict(id=r["id"],set=r["set"],kind=x["kind"],pr=x["pr"],writer=x["model"],arm=r["arm"],reviewer=r["reviewer"],rep=r["rep"],complete=int(g["complete"]),pins_substantive=sub(pin),pins_all=len(pin),other_substantive=sub(oth),other_all=len(oth),words=d["words"],seconds=d["sec"],**usage(r["id"],r["reviewer"])))
    for t in T[r["set"]]:
        hit=lambda gr,lab=None:int(any(t["test"] in f["tests"] and f["kind"]=="pins internals" and (lab is None or f["label"]==lab) for f in gr["findings"]))
        flags.append(dict(id=r["id"],set=r["set"],arm=r["arm"],reviewer=r["reviewer"],rep=r["rep"],test=t["test"],name=t["name"],broken14=t["broken14"],cause=t["cause"],sort=k1.get((r["set"],t["test"]),""),sort_second=k2.get((r["set"],t["test"]),""),pins=hit(g),pins_substantive=hit(g,"substantive"),any_finding=int(any(t["test"] in f["tests"] for f in F)),pins_second_grader=hit(g2) if g2 else ""))
for n,L in(("runs.csv",runs),("flags.csv",flags)):
    w=csv.DictWriter(open(O/n,"w"),L[0]); w.writeheader(); w.writerows(L)
print(len(runs),"reviews",len(flags),"flag rows")
