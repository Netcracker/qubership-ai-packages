#!/usr/bin/env python3
"""collisions.py: new tests whose full name occurs more than once in a report. For them the scorer kept the last result only.
A name can be wrongly broken when some placement has a passing copy, or wrongly surviving when every accepted placement also has a failing copy."""
from lib import *
import collections
def rep(raw,p):
    c=collections.defaultdict(list)
    for j in raw.glob(p+".*.json"):
        for tr in json.loads(j.read_text())["testResults"]:
            f=tr["name"]; f=f.split("/repo/",1)[1] if "/repo/" in f else re.sub(r"^.*?/ckpt/[^/]+/","",f)
            for a in tr["assertionResults"]: c[f,a["fullName"]].append(a["status"])
    return c
tot=dup=0; sus=[]
for l in (O/"results/runs.jsonl").read_text().splitlines():
    r=json.loads(l); d=json.loads((O/f"results/final/{r['run']}.json").read_text()); raw=O/"results/raw"/r["run"]; a=rep(raw,"after"); new=[tuple(x) for x in d["new_names"]]; tot+=len(new)
    D=[k for k in new if len(a[k])>1]; dup+=len(D)
    for h in("7","14"):
        br={(b["file"],b["name"]) for b in d["d"+h]["broken"]}; P={p:rep(raw,f"d{h}_{p}") for p in("A1","B1","A2","B2","C1","C2")}
        for k in new:
            S={p:c[k] for p,c in P.items() if c.get(k)}
            if not any(len(s)>1 for s in S.values()): continue
            if k in br and any("passed" in s for s in S.values()): sus.append(("maybe not broken",r["run"],r["slot"],h,k[1][-60:],{p:"".join(x[0] for x in s) for p,s in S.items()}))
            if k not in br and not any(set(s)=={"passed"} for s in S.values()): sus.append(("maybe broken",r["run"],r["slot"],h,k[1][-60:],{p:"".join(x[0] for x in s) for p,s in S.items()}))
print("new names",tot,"with copies",dup,"suspicious",len(sus))
for s in sus: print(*s)
