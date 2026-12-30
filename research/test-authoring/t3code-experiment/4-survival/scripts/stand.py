#!/usr/bin/env python3
"""stand.py S01 S02 ...: build the PR checkout and the +7/+14 checkpoints; the PR's own tests must pass on the PR code,
and the checkpoint's own version of the same files must pass on the checkpoint."""
import sys, traceback, time
from concurrent.futures import ThreadPoolExecutor
from lib import *
E=order()
def one(s):
    e=E[s]; res=dict(slot=s,pr=e["pr"]); t0=time.time()
    try:
        for tag,sha in (("pr",e["sha"]),("7",e["ckpt"]["7"]),("14",e["ckpt"]["14"])):
            d=W/("pr" if tag=="pr" else "ckpt")/(s if tag=="pr" else f"{s}_{tag}"); checkout(sha,d)
            fs=[f for f in e["test_files"] if (d/f).exists()]
            for attempt in range(2):
                r=vitest(d,fs) if fs else dict(tests={},errors={})
                bad=[k[1] for k,v in r["tests"].items() if v[0]=="failed"]
                if not bad and not r["errors"]: break
            res[tag]=dict(files=len(fs),tests=len(r["tests"]),failed=bad[:5],errors={k:v[-400:] for k,v in r["errors"].items()},attempt=attempt+1)
        res["ok"]=not res["pr"]["failed"] and not res["pr"]["errors"]
        res["ckpt_ok"]=all(not res[t]["failed"] and not res[t]["errors"] for t in ("7","14"))
    except Exception: res.update(ok=False,exc=traceback.format_exc()[-1500:])
    res["sec"]=round(time.time()-t0); (O/"data/stand").mkdir(exist_ok=True)
    (O/f"data/stand/{s}.json").write_text(json.dumps(res,indent=1)); print(s,res["ok"],res.get("ckpt_ok"),res["sec"],flush=True)
with ThreadPoolExecutor(5) as p: list(p.map(one,sys.argv[1:]))
