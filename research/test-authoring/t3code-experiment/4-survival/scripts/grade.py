#!/usr/bin/env python3
"""grade.py RUN...: grade finished writer runs (only after the agent's turn has ended; see results/done.txt). No model judgment."""
import sys, difflib, fcntl, traceback
from concurrent.futures import ThreadPoolExecutor
from lib import *
from make_run import snapshot
from select_prs import resolve
E=order(); RUNS={}
for l in open(O/"results/runs.jsonl"):
    r=json.loads(l); RUNS[r["run"]]=r
IMPORT=re.compile(r"import\s+(?:type\s+)?([^;]*?)\s+from\s+[\"']([^\"']+)[\"']",re.S)
def imports(t):
    m={}
    for c,spec in IMPORT.findall(t):
        for part in re.split(r"[{},]",c):
            part=re.sub(r"^type\s+","",part.strip()); bits=re.split(r"\s+as\s+",part); n=bits[-1].strip()
            if re.fullmatch(r"[A-Za-z_$][\w$]*",n): m[n]=(spec,None if bits[0].strip()=="*" else bits[0].strip())
    return m
ID=r"([A-Za-z_$][\w$]*)(?:\.([A-Za-z_$][\w$]*))?"
DI=re.compile(r"\b(?:Layer\.(succeed|mock|effect|sync|scoped)|Effect\.(provideService|provideServiceEffect)|Context\.(make|add))\s*\(\s*"+ID)
def doubles(part,full,sha,rel):
    im=imports(full); out=[]
    def own(spec): return spec.startswith((".","~/","#","@t3tools/"))
    for m in re.finditer(r"\bvi\.(?:mock|doMock)\s*\(\s*(?:import\s*\(\s*)?[\"']([^\"']+)[\"']",part):
        s=m[1]; out.append(("vi.mock","own" if own(s) else "external",(resolve(sha,rel,s) or s)))
    for m in re.finditer(r"\bvi\.spyOn\s*\(\s*"+ID,part):
        spec=im.get(m[1]); out.append(("vi.spyOn","own" if spec and own(spec[0]) else "external",(resolve(sha,rel,spec[0]) or spec[0]) if spec else m[1]))
    for m in DI.finditer(part):
        kind=m[1] or m[2] or m[3]; root,mem=m[4],m[5]; spec=im.get(root)
        if not spec: out.append((kind,"unresolved",root+(f".{mem}" if mem else ""))); continue
        if not own(spec[0]): out.append((kind,"external",f"{spec[0]}#{mem or root}")); continue
        out.append((kind,"own",f"{resolve(sha,rel,spec[0]) or spec[0]}#{(mem if spec[1] is None else spec[1])}"))
    ready=len(re.findall(r"\b[A-Z]\w*\.(?:layerTest\w*|testLayer\w*|layerNoop|disabled|makeTest\w*|layerMemory\w*)\b",part))
    return out,ready
def spans(path): return json.loads(subprocess.check_output(["node",S/"spans.cjs",str(path)],text=True))
PH=r"\x00|%[sdifjoO#%]|\$[A-Za-z_#][\w.]*"
def said(groups,body):
    """length of the longest quoted string in the call that ends a placeholder's value (Vitest cuts long values to 39 characters and an ellipsis)"""
    qs=[q for _,q in re.findall(r"([\"'`])((?:(?!\1)[^\n]){3,})\1",body)]+re.findall(r"\"([^\"\n]{3,})\"",body)
    return max([len(q) for g in groups if g for q in qs if (g.endswith(q[:39]+"…") if g.endswith("…") and len(q)>39 else g.endswith(q))],default=0)
def touched(path,old,new,names):
    """existing tests (by name) whose it/test call has a source text that no call of the earlier file has"""
    tmp=W/"tmp"/(uuid.uuid4().hex+Path(path).suffix); tmp.write_text(old)
    try: ol=old.split("\n"); before={"\n".join(ol[s["start"]-1:s["end"]]) for s in spans(tmp)}
    finally: tmp.unlink()
    nl=new.split("\n"); own={}; sp=spans(path); body=["\n".join(nl[s["start"]-1:s["end"]]) for s in sp]
    for i,s in enumerate(sp):
        if s["title"] is None: continue
        lit=re.split(PH,s["title"]); rx=re.compile(r"(?:^| )"+"(.*)".join(map(re.escape,lit))+"$",re.S)
        for n in names:
            m=rx.search(n)
            if m: own.setdefault(n,[]).append(((sum(map(len,lit)),said(m.groups(),body[i])),i))
    owner={n:{i for x,i in c if x==max(c)[0]} for n,c in own.items()}; rest=set(names)-set(owner); hit=set()
    for i,s in enumerate(sp):
        if body[i] not in before: hit|={n for n in names if i in owner.get(n,())} if s["title"] is not None else rest
    return hit
def dedupe(b):
    seen,out=set(),[]
    for ln in b.decode("utf-8","replace").split("\n"):
        s=ln.strip()
        if s.startswith("import ") and s.endswith(";"):
            if s in seen: continue
            seen.add(s)
        out.append(ln)
    return "\n".join(out).encode()
def merged(ours,base,theirs):
    td=W/"tmp"/uuid.uuid4().hex; td.mkdir()
    for n,b in (("o",ours),("b",base),("t",theirs)): (td/n).write_bytes(b)
    r=subprocess.run(["git","merge-file","-p","o","b","t"],cwd=td,capture_output=True); mode="clean"
    if r.returncode: r=subprocess.run(["git","merge-file","-p","--theirs","o","b","t"],cwd=td,capture_output=True); mode="theirs"
    shutil.rmtree(td); return dedupe(r.stdout),mode
def survive(rid,e,h,files,new):
    """files: {rel: writer bytes}; new: [(file, name)]. A test survives if it passes in any placement or repeat."""
    d=W/"ckpt"/f"{e['slot']}_{h}"; left=set(new); log={}; msg={}; modes={}
    with open(W/"ckpt"/f"{e['slot']}_{h}.lock","w") as lk:
        fcntl.flock(lk,fcntl.LOCK_EX); saved={r:((d/r).read_bytes() if (d/r).exists() else None) for r in files}
        A,B={},dict(files)
        for r,b in files.items():
            base=git("show",f"{e['sha']}:{r}",ok=True,raw=True)
            if base is None: A[r],modes[r]=b,"new file"
            elif saved[r] is None: A[r],modes[r]=b,"deleted later"
            else: A[r],modes[r]=merged(saved[r],base,b)
        try:
            for name,pl in (("A1",A),("B1",B),("A2",A),("B2",B)):
                if not left or (name[0]=="B" and A==B): continue
                for r,b in pl.items(): (d/r).parent.mkdir(parents=True,exist_ok=True); (d/r).write_bytes(b)
                fs=sorted({f for f,_ in left}); r=vitest(d,fs,O/f"results/raw/{rid}/d{h}_{name}")
                ok={k for k in left if r["tests"].get(k,("",))[0]=="passed"}; log[name]=dict(ran=len(left),passed=len(ok))
                for k in left-ok:
                    st=r["tests"].get(k); msg.setdefault(k,{})[name]=st[1] if st and st[0]=="failed" else "FILE: "+r["errors"].get(k[0],"test not found")
                left-=ok
        finally:
            for r,b in saved.items():
                if b is None: (d/r).unlink(missing_ok=True)
                else: (d/r).write_bytes(b)
    return dict(broken=[dict(file=f,name=n,msg=msg[(f,n)]) for f,n in sorted(left)],placements=log,modes=modes)
def grade(rid):
    rec=RUNS[rid]; e=E[rec["slot"]]; d=W/"runs"/rid; repo=d/"repo"; raw=O/f"results/raw/{rid}"; raw.mkdir(parents=True,exist_ok=True)
    before=json.loads((O/f"results/snap/{rid}.json").read_text()); after=snapshot(repo)
    ch=sorted(k for k in after if before.get(k)!=after[k] and not k.endswith((".tsbuildinfo",".ready"))); gone=sorted(k for k in before if k not in after)
    tests=[k for k in ch if TESTISH.search(k)]; prod=[k for k in ch if k not in tests]+gone
    runn=[k for k in tests if RUNNABLE.search(k)]; files={k:(repo/k).read_bytes() for k in tests}; pre={}
    for k in tests:
        if k in before:
            for rev in (e["sha"],e["parent"]):
                b=git("show",f"{rev}:{k}",ok=True,raw=True)
                if b is not None and hashlib.sha1(b).hexdigest()==before[k]: pre[k]=b
            assert k in pre,k
    add=dele=ready=0; dbl=[]
    for k in tests:
        new=files[k].decode("utf-8","replace"); old=pre.get(k,b"").decode("utf-8","replace")
        df=[l for l in difflib.unified_diff(old.split("\n"),new.split("\n"),lineterm="",n=0) if l[:3] not in ("+++","---")]
        p="\n".join(l[1:] for l in df if l[0]=="+"); m="\n".join(l[1:] for l in df if l[0]=="-")
        add+=sum(1 for l in p.split("\n") if l.strip()); dele+=sum(1 for l in m.split("\n") if l.strip())
        a,ra=doubles(p,new,e["sha"],k); b,rb=doubles(m,old,e["parent"],k); ready+=ra-rb
        dbl+=[[1,k,*x] for x in a]+[[-1,k,*x] for x in b]
        (raw/"files"/k).parent.mkdir(parents=True,exist_ok=True); (raw/"files"/k).write_bytes(files[k]); (raw/"files"/(k+".diff")).write_text("\n".join(df))
    if (d/"summary.json").exists(): shutil.copy(d/"summary.json",raw/"summary.json")
    names=set()
    ex=[k for k in runn if k in pre]
    if ex:
        try:
            for k in ex: (repo/k).write_bytes(pre[k])
            names=set(vitest(repo,ex,raw/"before")["tests"])
        finally:
            for k in ex: (repo/k).write_bytes(files[k])
    r=vitest(repo,runn,raw/"after") if runn else dict(tests={},errors={})
    changed=set()
    for k in ex: changed|={(k,n) for n in touched(repo/k,pre[k].decode(),files[k].decode(),[n for f,n in r["tests"] if f==k and (f,n) in names])}
    allnew=sorted(k for k in r["tests"] if (k not in names or k in changed) and r["tests"][k][0]!="skipped"); new=[k for k in allnew if r["tests"][k][0]=="passed"]
    base={}
    if new:
        try:
            subprocess.run(["python3",d/"_swap_product.py","to-base"],check=True); b=vitest(repo,sorted({f for f,_ in new}),raw/"base")
        finally: subprocess.run(["python3",d/"_swap_product.py","restore"],check=True)
        base=dict(red=[k[1] for k in new if b["tests"].get(k,("",))[0]=="failed"],load_errors={k:v[:300] for k,v in b["errors"].items() if not any(t[0]==k for t in b["tests"])})
    out=dict(rec,test_files=tests,product_changed=prod,added=add,deleted=dele,ready=ready,doubles=dbl,new_tests=len(new),new_names=new,changed_existing=sorted(changed),new_failing=[k for k in allnew if k not in new],after_errors=r["errors"],base=base)
    for h in ("7","14"): out["d"+h]=survive(rid,e,h,files,new) if new else None
    (O/"results/graded").mkdir(exist_ok=True); (O/f"results/graded/{rid}.json").write_text(json.dumps(out,indent=1))
    return out
def one(rid):
    try:
        o=grade(rid); print(rid,o["slot"],o["arm"],o["model"],"new",o["new_tests"],"fail",len(o["new_failing"]),"+",o["added"],"red",len(o["base"].get("red",[])),len(o["base"].get("load_errors",{})),"d7",len(o["d7"]["broken"]) if o["d7"] else None,"d14",len(o["d14"]["broken"]) if o["d14"] else None,"prod",o["product_changed"],flush=True)
    except Exception: print(rid,"ERROR",traceback.format_exc()[-900:],flush=True)
if __name__=="__main__":
    G=O/"results/graded"; G.mkdir(exist_ok=True); sent=set()
    with ThreadPoolExecutor(6) as p:
        while True:
            global_done=set((O/"results/done.txt").read_text().split()); have={x.stem for x in G.glob("*.json")}
            for l in open(O/"results/runs.jsonl"):
                r=json.loads(l); RUNS[r["run"]]=r
            for r in sorted(global_done-have-sent): sent.add(r); p.submit(one,r)
            if sys.argv[1:]!=["watch"] or (O/"results/stop_grading").exists(): break
            time.sleep(4)
