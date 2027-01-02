#!/usr/bin/env python3
"""Build the candidate pool and draw the PR order with a recorded seed. Reads only git history (own bare clone)."""
import json, posixpath, random, re, subprocess
from collections import Counter
from functools import lru_cache
from pathlib import Path
OUT=Path("/home/t3/research/2026-12-29-test-survival"); GIT="/home/t3/tmp/test-survival/t3code.git"
STUDY=Path("/home/t3/research/2026-12-28-test-authoring-rewrite/data")
SEED=20261229; TIP="8046132459d"; DAY=86400; HORIZON=14
def git(*a,ok=False):
    r=subprocess.run(["git","-C",GIT,*a],capture_output=True)
    if r.returncode and not ok: raise RuntimeError(r.stderr.decode())
    return r.stdout.decode("utf-8","replace") if r.returncode==0 else None
@lru_cache(20000)
def show(rev,p): return git("show",f"{rev}:{p}",ok=True)
@lru_cache(64)
def tree(rev): return frozenset(git("ls-tree","-r","--name-only",rev).splitlines())
TEST=re.compile(r"\.(test|spec|e2e)\.(ts|tsx|mts|mjs|js)$|/__tests__/|testkit|/fixtures?/|/test/|[tT]esting/")
RUN=re.compile(r"\.test\.(ts|tsx)$")
ROOT=re.compile(r"^(apps/(server|desktop|web|mobile)|infra/[^/]+|packages/[^/]+)/src/.*\.tsx?$")
DECL=re.compile(r"(?:^|\n)\s*(?:it|test)(?:\.\w+)*(?:\([^\n]*\))?\s*\(\s*(['\"`])((?:\\.|(?!\1).)+)\1")
IMP=re.compile(r"import\s+(?!type\b)([^;]*?)\s+from\s+[\"']([^\"']+)[\"']",re.S)
SVC=re.compile(r"class\s+(\w+)\s+extends\s+Context\.Service\b")
def resolve(rev,frm,spec):
    t=tree(rev)
    if spec.startswith("."): base=posixpath.normpath(posixpath.join(posixpath.dirname(frm),spec))
    elif spec.startswith("@t3tools/"):
        parts=spec.split("/",2); base=f"packages/{parts[1]}/src/{parts[2] if len(parts)>2 else 'index'}"
    elif spec.startswith("~/"): base="/".join(frm.split("/")[:2])+"/src/"+spec[2:]
    else: return None
    for c in (base,base+".ts",base+".tsx",base+"/index.ts",re.sub(r"\.js$",".ts",base)):
        if c in t: return c
    return None
def deps(rev,f):
    """own modules imported at run time by f, and those among them whose Context.Service f obtains with yield*"""
    txt=show(rev,f) or ""; d,s=set(),[]
    for clause,spec in IMP.findall(txt):
        p=resolve(rev,f,spec)
        if not p or TEST.search(p): continue
        d.add(p)
        tags=set(SVC.findall(show(rev,p) or ""))
        if not tags: continue
        ns=re.search(r"\*\s+as\s+(\w+)",clause)
        for tag in tags:
            if ns: used=re.search(rf"yield\*\s+{ns[1]}\.{tag}\b",txt)
            else:
                m=re.search(rf"\b{tag}\b(?:\s+as\s+(\w+))?",clause)
                used=m and re.search(rf"yield\*\s+{(m[1] or tag)}\b",txt)
            if used: s.append(f"{p}#{tag}")
    return d,s
def main():
    used=set()
    for f in STUDY.glob("sample*.json"):
        doc=json.loads(f.read_text())
        for v in (doc.values() if isinstance(doc,dict) else [doc]):
            if isinstance(v,list): used|={x["pr"] for x in v if isinstance(x,dict) and "pr" in x}
    log=[]; cur=None
    for ln in git("log","--first-parent","--no-renames","--numstat","--format=C\t%H\t%P\t%ct\t%s","--since=2026-10-10",TIP).splitlines():
        if ln.startswith("C\t"):
            _,h,p,ts,sub=ln.split("\t",4); cur=dict(sha=h,parents=p.split(),ts=int(ts),subject=sub,files=[]); log.append(cur)
        elif ln.strip():
            a,d,p=ln.split("\t",2); cur["files"].append((int(a) if a.isdigit() else 0,int(d) if d.isdigit() else 0,p))
    log.reverse(); tip_ts=log[-1]["ts"]; why=Counter(); pool=[]
    start=1792886400 # 2026-10-25 00:00 UTC, as in the earlier study
    for i,c in enumerate(log):
        if c["ts"]<start: continue
        def no(r): why[r]+=1
        if len(c["parents"])!=1: no("not single parent"); continue
        m=re.search(r"\(#(\d+)\)$",c["subject"])
        if not m: no("no PR number"); continue
        pr=int(m[1])
        if pr in used: no("used in the earlier study"); continue
        if re.match(r"(revert|chore|docs|i18n|test|ci|build|style)\b",c["subject"],re.I): no("revert/chore/docs/test"); continue
        if c["ts"]+HORIZON*DAY>tip_ts: no("less than 14 days of history"); continue
        tests=[(a,d,p) for a,d,p in c["files"] if RUN.search(p)]
        prod=[(a,d,p) for a,d,p in c["files"] if ROOT.match(p) and not TEST.search(p)]
        if not tests or not prod: no("no tests or no product code"); continue
        if any(".browser.test." in p or ".e2e." in p for _,_,p in c["files"]): no("browser or e2e test"); continue
        n=sum(a+d for a,d,_ in prod)
        if not 8<=n<=500 or len(prod)>12 or len(tests)>5: no("size out of bounds"); continue
        sha,parent=c["sha"],c["parents"][0]
        t=tree(sha)
        if any(p not in t for _,_,p in tests): no("deletes a test file"); continue
        svc={}; alldeps={}
        for _,_,p in prod:
            if p not in t: continue
            d,s=deps(sha,p)
            if s: svc[p]=sorted(s); alldeps[p]=sorted(d)
        if not svc: no("changed module uses no own service"); continue
        added="\n".join(l[1:] for l in git("diff","-U0",parent,sha,"--",*[p for _,_,p in tests]).splitlines() if l.startswith("+") and not l.startswith("+++"))
        if len(DECL.findall(added))<1: no("adds no test"); continue
        own,dep=set(svc),set().union(*alldeps.values()); hm=hd=0; ck={}
        for j in range(i+1,len(log)):
            l=log[j]
            if l["ts"]>c["ts"]+HORIZON*DAY: break
            fs={p for _,_,p in l["files"]}; hm+=bool(fs&own); hd+=bool(fs&(dep-own))
            if l["ts"]<=c["ts"]+7*DAY: ck["7"]=l["sha"]
            ck["14"]=l["sha"]
        if not hm+hd: no("module and dependencies unchanged in 14 days"); continue
        if len(ck)<2: no("no checkpoint"); continue
        pool.append(dict(pr=pr,sha=sha,parent=parent,ts=c["ts"],subject=c["subject"],prod_files=[p for _,_,p in prod],
            test_files=[p for _,_,p in tests],prod_lines=n,services=svc,deps=alldeps,later_module_commits=hm,later_dep_commits=hd,ckpt=ck))
    pool.sort(key=lambda x:x["pr"]); order=list(pool); random.Random(SEED).shuffle(order)
    for k,x in enumerate(order[:60]): x["slot"]=f"S{k+1:02d}"
    (OUT/"data/pool.json").write_text(json.dumps(dict(seed=SEED,tip=TIP,scanned=sum(why.values())+len(pool),excluded=dict(why),pool=len(pool),order=[x["pr"] for x in order]),indent=1))
    (OUT/"data/order.json").write_text(json.dumps(order[:60],indent=1))
    print(len(pool),dict(why))
    for x in order[:45]: print(x["slot"],x["pr"],x["prod_lines"],len(x["test_files"]),x["later_module_commits"],x["later_dep_commits"],len(sum(x["services"].values(),[])),x["subject"][:80])
if __name__=="__main__": main()
