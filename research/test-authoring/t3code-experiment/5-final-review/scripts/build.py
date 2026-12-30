#!/usr/bin/env python3
"""build.py SET:ARM:REVIEWER:REP ...: create one blinded review directory per argument (random name) and record it in results/runs.jsonl."""
import fcntl, hashlib, json, os, re, secrets, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O=Path(__file__).resolve().parent.parent; T=Path("/home/t3/tmp/fr-internals"); ST=Path("/home/t3/research/2026-12-29-test-survival"); GIT="/home/t3/tmp/test-survival/t3code.git"
SETS={x["set"]:x for x in json.loads((O/"data/sets.json").read_text())}; ORDER={x["slot"]:x for x in json.loads((ST/"data/order.json").read_text())}
src=Path("/home/t3/research/2026-12-29-skill-hypotheses-fable/scripts/prepare_export.py").read_text(); ns={"__name__":"x"}; exec(compile(src,"pe","exec"),ns)
SKIP={"node_modules",".git",".turbo","dist",".vite",".vite-temp",".repos",".vitest-cache","coverage"}
ENV={**os.environ,"GIT_CONFIG_GLOBAL":"/dev/null","GIT_AUTHOR_NAME":"base","GIT_AUTHOR_EMAIL":"base@example.invalid","GIT_COMMITTER_NAME":"base","GIT_COMMITTER_EMAIL":"base@example.invalid","GIT_AUTHOR_DATE":"2026-01-01T00:00:00Z","GIT_COMMITTER_DATE":"2026-01-01T00:00:00Z"}
def export(sha,dst):
    dst.mkdir(parents=True); a=subprocess.Popen(["git","-C",GIT,"archive",sha,"--",".",":!.repos"],stdout=subprocess.PIPE)
    subprocess.run(["tar","-x","-C",str(dst)],stdin=a.stdout,check=True); assert a.wait()==0; ns["neutralize_policy"](dst)
    p=dst/"AGENTS.md"
    if p.exists(): p.write_text(p.read_text().replace("Run tests via `../run_tests.sh <package_dir> <test_file>`.","Tests cannot be run in this environment."))
def template(name):
    """one checked tree per test set: HEAD = PR base, worktree = product diff + the writer's tests"""
    x=SETS[name]; e=ORDER[x["slot"]]; d=T/"tpl"/name
    if (d/".ok").exists(): return d/"repo"
    if d.exists(): shutil.rmtree(d)
    repo=d/"repo"; export(e["parent"],repo); g=lambda *a:subprocess.run(["git","-C",str(repo),*a],check=True,capture_output=True,text=True,env=ENV).stdout
    g("init","-q","-b","work"); g("config","gc.auto","0"); g("add","-A","-f"); g("commit","-qm","base")
    snap=json.loads((ST/f"results/snap/{x['run']}.json").read_text()); after=d/"after"; export(e["sha"],after)
    old=set(g("ls-files").splitlines())
    for rel in old-set(snap):
        if not SKIP&set(Path(rel).parts) and not (repo/rel).is_symlink(): (repo/rel).unlink()
    H=lambda p:hashlib.sha1(p.read_bytes()).hexdigest(); bad=[]
    for rel,h in snap.items():
        if rel=="AGENTS.md": continue
        if (repo/rel).is_file() and H(repo/rel)==h: continue
        s=after/rel
        if s.is_file() and H(s)==h: (repo/rel).parent.mkdir(parents=True,exist_ok=True); shutil.copy(s,repo/rel)
        else: bad.append(rel)
    assert not bad,(name,bad[:5]); shutil.rmtree(after)
    src=ST/f"results/raw/{x['run']}/files"; tests=[p for p in src.rglob("*") if p.is_file() and p.suffix!=".diff"]
    for p in tests: q=repo/p.relative_to(src); q.parent.mkdir(parents=True,exist_ok=True); shutil.copy(p,q)
    g("add","-A","-N","-f","."); st=g("diff","HEAD","--stat"); (O/"data/diffstat").mkdir(exist_ok=True); (O/f"data/diffstat/{name}.txt").write_text(st)
    (d/".ok").write_text(""); print("template",name,len(tests),"test files;",st.splitlines()[-1],flush=True); return repo
def one(spec):
    name,arm,rev,rep=spec.split(":"); rid="v"+secrets.token_hex(4); d=T/"runs"/rid; d.mkdir(parents=True)
    subprocess.run(["cp","-a","--reflink=auto",str(T/"tpl"/name/"repo"),str(d/"repo")],check=True)
    shutil.copytree(O/"skills"/arm,d/"skills"); shutil.copy(ST/f"data/task/{SETS[name]['slot']}.md",d/"TASK.md")
    rec=dict(id=rid,set=name,arm=arm,reviewer=rev,rep=int(rep),created=time.strftime("%FT%T"))
    with open(O/"results/runs.jsonl","a") as f: fcntl.flock(f,fcntl.LOCK_EX); f.write(json.dumps(rec)+"\n")
    print(rid,spec,flush=True)
if __name__=="__main__":
    with ThreadPoolExecutor(4) as p:
        list(p.map(template,sorted({s.split(":")[0] for s in sys.argv[1:]}))); list(p.map(one,[s for s in sys.argv[1:] if ":" in s]))
