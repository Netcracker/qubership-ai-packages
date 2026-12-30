#!/usr/bin/env python3
"""recheck.py: grade a random sample again on clean trees into a separate folder and compare with results/final."""
import sys, random, lib
from pathlib import Path
O1=lib.O; O2=lib.W/"recheck"; (O2/"results").mkdir(parents=True,exist_ok=True)
for n in("scripts","data"): (O2/n).exists() or (O2/n).symlink_to(O1/n)
for n in("runs.jsonl","snap","done.txt"): (O2/"results"/n).exists() or (O2/"results"/n).symlink_to(O1/"results"/n)
lib.O=O2
import grade, finalize, json
from concurrent.futures import ThreadPoolExecutor
runs=[json.loads(l) for l in (O1/"results/runs.jsonl").read_text().splitlines()]; grade.RUNS.update({r["run"]:r for r in runs}); (O2/"results/graded").mkdir(exist_ok=True)
other=sorted(r["run"] for r in runs if r["slot"]!="S05"); rnd=random.Random(20261229); a=rnd.sample(other,10)
F=lambda r:json.loads((O1/f"results/final/{r}.json").read_text()); hit=[r for r in other if r not in a and F(r)["d14"] and F(r)["d14"]["broken"]]; b=rnd.sample(hit,5)
def key(d): return (d["new_tests"],sorted(d["base"]["red"]),*[sorted((x["file"],x["name"]) for x in d[h]["broken"]) for h in("d7","d14")])
def one(r):
    p=O2/f"results/final/{r}.json"
    if not p.exists(): grade.grade(r); finalize.fin(r)
    x,y=key(F(r)),key(json.loads(p.read_text())); print("random" if r in a else "broken",r,grade.RUNS[r]["slot"],"new",x[0],"red",len(x[1]),"d7",len(x[2]),"d14",len(x[3]),"SAME" if x==y else f"DIFFERENT now new {y[0]} red {len(y[1])} d7 {len(y[2])} d14 {len(y[3])}",flush=True)
def safe(r):
    try: one(r)
    except Exception as e: print(r,"ERROR",repr(e)[:500],flush=True)
with ThreadPoolExecutor(6) as p: list(p.map(safe,a+b))
print("done",flush=True)
