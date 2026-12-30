#!/usr/bin/env python3
"""harness.py: for each broken test, does the project's own untouched test in the same file, run from the PR-era file as is (placement B1),
fail at +14 with the same first error line? `setup` is true when the clean transfer C1
still fails with the error that the ready file gives by itself (at least half of its own tests, or the whole file fails to load)."""
import sys, collections
from lib import *
key=json.loads((O/"results/case_key.json").read_text()); norm=lambda m:re.sub(r"/home/\S+?/(ckpt|runs)/[^/]+/(repo/)?|0x\w+|\b[0-9a-f]{8,}\b|\d+","#",(m or "").split("\n")[0])[:160]
out={}
for c,k in key.items():
    d=json.loads((O/f"results/final/{k['run']}.json").read_text()); new={tuple(x) for x in d["new_names"]}; old={}; lerr=set()
    for f in (O/"results/raw"/k["run"]).glob(f"d{k['h']}_B1.*.json"):
        for tr in json.loads(f.read_text())["testResults"]:
            p=tr["name"].split(f"_{k['h']}/",1)[-1]
            if tr["status"]=="failed" and not tr["assertionResults"]: lerr.add(p)
            for a in tr["assertionResults"]:
                if (p,a["fullName"]) not in new: old.setdefault(p,[]).append((a["status"],norm((a.get("failureMessages") or [""])[0])))
    for i,(f,n) in enumerate(k["tests"],1):
        b=next(x for x in d["d"+k["h"]]["broken"] if (x["file"],x["name"])==(f,n)); sig=norm(b["msg"].get("B1") or b["msg"].get("A1") or next(iter(b["msg"].values())))
        o=old.get(f,[]); out[f"{c} T{i}"]=dict(slot=d["slot"],file=f,load_error=f in lerr,old=len(o),old_failed=sum(s=="failed" for s,_ in o),same=sum(m==sig and s=="failed" for s,m in o),sig=sig,sig_c=(sc:=norm(b["msg"].get("C1"))),setup=bool(sc) and ((f in lerr and sc==sig) or sum(m==sc and s=="failed" for s,m in o)>=max(1,len(o)/2)))
(O/"results/harness.json").write_text(json.dumps(out,indent=1))
g=collections.Counter((v["slot"],"SETUP" if v["setup"] else "own",v["file"].split("/")[-1],v["old_failed"],"of",v["old"],"old tests fail; load error" if v["load_error"] else "old tests fail",v["sig_c"][:70]) for v in out.values())
for x,n in sorted(g.items()): print(n,*x,sep=" | ")
