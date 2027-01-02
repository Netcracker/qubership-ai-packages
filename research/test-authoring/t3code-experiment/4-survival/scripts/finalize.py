#!/usr/bin/env python3
"""finalize.py [watch]: from results/graded and results/raw make results/final/<run>.json: new tests by the final rule and
survivors after the syntax-tree placement C1, C2. A run whose set of new tests grew goes to results/regrade.txt instead."""
import tempfile
from grade import *
F=O/"results/final"; F.mkdir(exist_ok=True)
def newset(d):
    raw=O/"results/raw"/d["run"]; e=E[d["slot"]]; ch=set(); tests={}; before=set()
    for tag in ("after","before"):
        for f in raw.glob(tag+".*.json"):
            for tr in json.loads(f.read_text())["testResults"]:
                k=tr["name"].split("/repo/",1)[-1]
                for a in tr["assertionResults"]:
                    if tag=="before": before.add((k,a["fullName"]))
                    else: tests[(k,a["fullName"])]=a["status"]
    snap=json.loads((O/f"results/snap/{d['run']}.json").read_text())
    for k in d["test_files"]:
        if not RUNNABLE.search(k) or k not in snap: continue
        for rev in(e["sha"],e["parent"]):
            b=git("show",f"{rev}:{k}",ok=True,raw=True)
            if b is not None and hashlib.sha1(b).hexdigest()==snap[k]: pre=b
        f=raw/"files"/k; ch|={(k,n) for n in touched(f,pre.decode(),f.read_text(),[n for g,n in tests if g==k and (g,n) in before])}
    return sorted(k for k in tests if (k not in before or k in ch) and tests[k]=="passed"),ch
def graft(base,ours,later,suf):
    with tempfile.TemporaryDirectory(dir=W/"tmp") as t:
        t=Path(t); ps=[]
        for n,b in(("b",base),("w",ours),("l",later)): (t/(n+suf)).write_bytes(b); ps.append(str(t/(n+suf)))
        return subprocess.run(["node",str(S/"graft.cjs"),*ps,suf],check=True,capture_output=True,env={**os.environ,"TMPDIR":str(t)}).stdout
def rescue(d,h,left):
    e=E[d["slot"]]; ck=W/"ckpt"/f"{d['slot']}_{h}"; files={k:(O/"results/raw"/d["run"]/"files"/k).read_bytes() for k in d["test_files"]}; msg={}; log={}
    with open(W/"ckpt"/f"{d['slot']}_{h}.lock","w") as lk:
        fcntl.flock(lk,fcntl.LOCK_EX); saved={r:((ck/r).read_bytes() if (ck/r).exists() else None) for r in files}
        try:
            for r,b in files.items():
                base=git("show",f"{e['sha']}:{r}",ok=True,raw=True)
                out=b if base is None or saved[r] is None or not r.endswith((".ts",".tsx")) else graft(base,b,saved[r],Path(r).suffix)
                (ck/r).parent.mkdir(parents=True,exist_ok=True); (ck/r).write_bytes(out)
                p=O/f"results/raw/{d['run']}/files_C{h}"/r; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(out)
            for name in("C1","C2"):
                if not left: break
                r=vitest(ck,sorted({f for f,_ in left}),O/f"results/raw/{d['run']}/d{h}_{name}")
                ok={k for k in left if r["tests"].get(k,("",))[0]=="passed"}; log[name]=dict(ran=len(left),passed=len(ok))
                for k in left-ok:
                    st=r["tests"].get(k); msg.setdefault(k,{})[name]=st[1] if st and st[0]=="failed" else "FILE: "+r["errors"].get(k[0],"test not found")
                left=left-ok
        finally:
            for r,b in saved.items():
                if b is None: (ck/r).unlink(missing_ok=True)
                else: (ck/r).write_bytes(b)
    return left,msg,log
def fin(rid):
    d=json.loads((O/f"results/graded/{rid}.json").read_text()); new,ch=newset(d); old={tuple(x) for x in d["new_names"]}
    if set(new)-old: return "GREW",len(old),len(new)
    names={n for _,n in new}; d["changed_existing"]=sorted(ch); d["new_names"]=new; d["base"]["red"]=[n for n in d["base"].get("red",[]) if n in names] ; was=d["new_tests"]; d["new_tests"]=len(new); note=[]
    for h in("7","14"):
        s=d["d"+h]
        if not s: continue
        bk={(b["file"],b["name"]):b for b in s["broken"] if (b["file"],b["name"]) in set(new)}; n0=len(s["broken"])
        left=set(bk)
        if left:
            left,msg,log=rescue(d,h,left); s["placements"].update(log)
            for k in left: bk[k]["msg"].update(msg[k])
        s["broken"]=[bk[k] for k in sorted(left)]; note.append(f"d{h} {n0}->{len(bk)}->{len(left)}")
    (F/f"{rid}.json").write_text(json.dumps(d,indent=1)); return "ok",was,len(new),*note
def one(rid):
    try: print(rid,RUNS[rid]["slot"],*fin(rid),flush=True)
    except Exception: print(rid,"ERROR",traceback.format_exc()[-900:],flush=True)
if __name__=="__main__":
    sent=set()
    with ThreadPoolExecutor(6) as p:
        while True:
            have={x.stem for x in (O/"results/graded").glob("*.json")}; done={x.stem for x in F.glob("*.json")}
            for r in sorted(have-done-sent): sent.add(r); p.submit(one,r)
            if sys.argv[1:]!=["watch"] or len(sent|done)>=200: break
            time.sleep(10)
