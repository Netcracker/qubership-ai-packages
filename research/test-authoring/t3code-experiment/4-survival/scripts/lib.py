import json, os, re, shutil, subprocess, time, hashlib, uuid
from pathlib import Path
O=Path("/home/t3/research/2026-12-29-test-survival"); W=Path("/home/t3/tmp/test-survival"); GIT=str(W/"t3code.git")
os.environ["TMPDIR"]=str(W/"tmp"); (W/"tmp").mkdir(exist_ok=True)
S=O/"scripts"; STORE="/home/t3/.local/share/pnpm/store/v11"
RUNNABLE=re.compile(r"\.test\.(ts|tsx)$")
TESTISH=re.compile(r"(\.(test|spec|e2e)\.(ts|tsx|js|jsx|mts|mjs|cjs)$|__tests__/|testkit|/fixtures/|[Tt]est[A-Z_/.-])")
SKIP={"node_modules",".turbo","dist",".vite",".vite-temp",".repos",".vitest-cache","coverage"}
def git(*a,ok=False,raw=False):
    r=subprocess.run(["git","-C",GIT,*a],capture_output=True)
    if r.returncode:
        if ok: return None
        raise RuntimeError(r.stderr.decode())
    return r.stdout if raw else r.stdout.decode("utf-8","replace")
def order(): return {x["slot"]:x for x in json.loads((O/"data/order.json").read_text())}
def checkout(sha,dst):
    dst=Path(dst)
    if (dst/".ready").exists(): return 0
    if dst.exists(): shutil.rmtree(dst)
    dst.mkdir(parents=True)
    a=subprocess.Popen(["git","-C",GIT,"archive",sha],stdout=subprocess.PIPE)
    subprocess.run(["tar","-x","-C",str(dst)],stdin=a.stdout,check=True); assert a.wait()==0
    t=time.time()
    for extra in (["--prefer-offline"],[]):
        r=subprocess.run([S/"slotrun","timeout","-k","15","420",S/"run_isolated.sh","vp","i","--frozen-lockfile","--","--store-dir",STORE,*extra],cwd=dst,capture_output=True,text=True)
        if r.returncode==0: break
    else: raise RuntimeError("vp i: "+(r.stdout+r.stderr)[-1500:])
    (dst/".ready").write_text(sha); return time.time()-t
def pkg_of(rel):
    p=rel.split("/"); return "/".join(p[:2]),"/".join(p[2:])
def vitest(repo,files,keep=None,timeout=240):
    """Run test files; return {tests:{(file,fullName):(status,message)}, errors:{file:msg}}. `keep`: path prefix for raw JSON."""
    repo=Path(repo); by={}
    for f in files:
        k,i=pkg_of(f); by.setdefault(k,[]).append(i)
    tests,errors={},{}
    for pkg,inn in by.items():
        out=Path(f"{keep}.{pkg.replace('/','_')}.json") if keep else W/"tmp"/f"{uuid.uuid4().hex}.json"
        out.parent.mkdir(parents=True,exist_ok=True); out.unlink(missing_ok=True)
        ex=["--project","unit"] if pkg=="apps/web" else []
        if not (repo/pkg).exists():
            for i in inn: errors[f"{pkg}/{i}"]="PACKAGE_MISSING"
            continue
        r=subprocess.run([S/"slotrun","timeout","-k","15",str(timeout),S/"run_isolated.sh","vp","test","run","--maxWorkers=3","--testTimeout=20000","--hookTimeout=20000","--reporter=json",f"--outputFile={out}",*ex,*inn],cwd=repo/pkg,capture_output=True,text=True)
        seen=set()
        if out.exists() and out.stat().st_size:
            for tr in json.loads(out.read_text()).get("testResults",[]):
                f=tr["name"].split(str(repo)+"/",1)[-1]; seen.add(f); a=tr.get("assertionResults",[])
                if tr.get("status")=="failed" and not any(x["status"]=="failed" for x in a): errors[f]=(tr.get("message") or "file error")[:3000]
                for x in a: tests[(f,x["fullName"])]=(x["status"],"\n".join(m or "" for m in x.get("failureMessages") or [])[:3000])
        for i in inn:
            if f"{pkg}/{i}" not in seen: errors.setdefault(f"{pkg}/{i}",f"NOT_RUN rc={r.returncode} "+(r.stdout+r.stderr)[-1500:])
        if not keep: out.unlink(missing_ok=True)
    return dict(tests=tests,errors=errors)
def machine():
    m={l.split(":")[0]:int(l.split()[1])//1024 for l in open("/proc/meminfo")}; s=shutil.disk_usage("/tmp"); h=shutil.disk_usage("/home/t3")
    return f"load {os.getloadavg()[0]:.0f} memfree {m['MemAvailable']}MB /tmp free {s.free>>20}MB /home free {h.free>>30}GB"
