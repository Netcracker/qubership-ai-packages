#!/usr/bin/env python3
"""contamination.py: which gradings could have used the dirty S05 +14 tree. Three independent checks, all must agree.
1 saved grafts: each file in raw/<run>/files_C<h> is a pure function of (PR file, writer's file, later file): recompute with the later
  file from git and compare bytes. 2 clock: the last raw Vitest report made on each tree against the moment of the first kill.
3 run copies: every run's repo still holds the writer's saved tests and the PR product, so no other grading was cut in the middle."""
import datetime
from concurrent.futures import ThreadPoolExecutor
from finalize import *
KILL=datetime.datetime(2026,12,29,21,19,30).timestamp(); FIX=(O/"logs/superseded/dirty_S05_14/storageCleanup.test.ts").stat().st_mtime
def grafts(rid):
    e=E[RUNS[rid]["slot"]]; raw=O/"results/raw"/rid; bad=[]; n=0
    for h in("7","14"):
        for p in (raw/f"files_C{h}").rglob("*"):
            if not p.is_file(): continue
            r=str(p.relative_to(raw/f"files_C{h}")); b=(raw/"files"/r).read_bytes(); base=git("show",f"{e['sha']}:{r}",ok=True,raw=True); later=git("show",f"{e['ckpt'][h]}:{r}",ok=True,raw=True)
            out=b if base is None or later is None or not r.endswith((".ts",".tsx")) else graft(base,b,later,p.suffix); n+=1
            if out!=p.read_bytes(): bad.append((h,r))
    return rid,n,bad
def copies(rid):
    e=E[RUNS[rid]["slot"]]; repo=W/"runs"/rid/"repo"; raw=O/"results/raw"/rid/"files"; snap=json.loads((O/f"results/snap/{rid}.json").read_text())
    w={str(p.relative_to(raw)) for p in raw.rglob("*") if p.is_file() and not p.name.endswith(".diff")}; now=snapshot(repo)
    return rid,[r for r in w if (repo/r).read_bytes()!=(raw/r).read_bytes()]+[k for k in snap if k not in w and now.get(k)!=snap[k] and not k.endswith((".tsbuildinfo",".ready"))]
if __name__=="__main__":
    ids=sorted(RUNS) if len(sys.argv)<4 else sorted(RUNS)[int(sys.argv[2])::int(sys.argv[3])]
    with ThreadPoolExecutor(3) as p:
        if sys.argv[1]=="grafts":
            t=0
            for r,n,b in p.map(grafts,ids):
                t+=n
                if b: print("graft differs",r,RUNS[r]["slot"],b)
            print("grafts recomputed",t)
        if sys.argv[1]=="copies":
            for r,b in p.map(copies,ids):
                if b: print("copy differs",r,b[:4])
            print("copies checked",len(ids))
    if sys.argv[1]=="clock":
        late=[]
        for r in ids:
            for f in (O/"results/raw"/r).glob("d*_*.json"):
                if f.stat().st_mtime>=KILL: late.append((r,RUNS[r]["slot"],f.name.split(".")[0],datetime.datetime.fromtimestamp(f.stat().st_mtime).strftime("%H:%M:%S")))
        print("reports made after",datetime.datetime.fromtimestamp(KILL).strftime("%H:%M:%S")); [print(" ",*x) for x in sorted(late,key=lambda x:x[3])]
