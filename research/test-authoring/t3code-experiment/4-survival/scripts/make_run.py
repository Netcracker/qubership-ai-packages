#!/usr/bin/env python3
"""make_run.py SLOT:ARM:MODEL:REP ... : create blinded writer directories (random names; the brief never names the arm)."""
import sys, secrets, fcntl
from concurrent.futures import ThreadPoolExecutor
from lib import *
src=Path("/home/t3/research/2026-12-29-skill-hypotheses-fable/scripts/prepare_export.py").read_text()
ns={"__name__":"x"}; exec(compile(src,"pe","exec"),ns)
RUN_SH=ns["RUN_TESTS_SH_TEMPLATE"].replace('python3 "__MACHINE_RUN__" --label "$LABEL" -- \\\n',f'"{S}/slotrun" \\\n').replace("__RUN_ISO__",str(S/"run_isolated.sh")).replace("--maxWorkers=4","--maxWorkers=3")
assert "MACHINE_RUN" not in RUN_SH
ISTEST=re.compile(r"\.(test|spec|e2e)\.(ts|tsx|js|jsx|mts|mjs|cjs)$|__tests__/|testkit|/fixtures/|/test/|[tT]esting/")
def snapshot(repo):
    out={}
    for r,ds,fs in os.walk(repo):
        ds[:]=[d for d in ds if d not in SKIP]
        for f in fs:
            p=Path(r)/f
            if not p.is_symlink(): out[str(p.relative_to(repo))]=hashlib.sha1(p.read_bytes()).hexdigest()
    return out
def one(spec):
    slot,arm,model,rep=spec.split(":"); e=order()[slot]; rid="r"+secrets.token_hex(4); d=W/"runs"/rid; repo=d/"repo"; tpl=W/"pr"/slot; repo.mkdir(parents=True)
    a=subprocess.Popen(["git","-C",GIT,"archive",e["sha"],"--",".",":!.repos"],stdout=subprocess.PIPE)
    subprocess.run(["tar","-x","-C",str(repo)],stdin=a.stdout,check=True); assert a.wait()==0
    nm=subprocess.check_output(["find",".","-path","./.repos","-prune","-o","-name","node_modules","-prune","-print"],cwd=tpl,text=True).split()
    for n in [*nm,".repos"]:
        if (tpl/n).exists(): (repo/n).parent.mkdir(parents=True,exist_ok=True); subprocess.run(["cp","-al",str(tpl/n),str(repo/n)],check=True)
    for c in subprocess.check_output(["find",".","-path","*/node_modules/.vite*","-prune","-print"],cwd=repo,text=True).split():
        shutil.rmtree(repo/c,ignore_errors=True)
    man=dict(added=[],modified=[],deleted=[],reverted_test_files=[]); par=e["parent"]
    for ln in git("diff","--no-renames","--name-status",par,e["sha"]).splitlines():
        st,rel=ln.split("\t")[0],ln.split("\t")[-1]
        if ISTEST.search(rel):
            man["reverted_test_files"].append(rel)
            if st=="A": (repo/rel).unlink()
            else: (repo/rel).parent.mkdir(parents=True,exist_ok=True); (repo/rel).write_bytes(git("show",f"{par}:{rel}",raw=True))
        else: man[{"A":"added","D":"deleted"}.get(st[0],"modified")].append(rel)
    ns["neutralize_policy"](repo)
    for name,rev,rels in (("before_pr_product",par,man["modified"]+man["deleted"]),("after_pr_product",e["sha"],man["added"]+man["modified"])):
        (d/name).mkdir()
        for rel in rels: (d/name/rel).parent.mkdir(parents=True,exist_ok=True); (d/name/rel).write_bytes(git("show",f"{rev}:{rel}",raw=True))
    (d/"before_pr_product/manifest.json").write_text(json.dumps(man,indent=1))
    (d/"product_diff.patch").write_text(git("diff",par,e["sha"],"--",*man["added"],*man["modified"],*man["deleted"]))
    shutil.copy(O/f"data/task/{slot}.md",d/"TASK.md")
    (d/"_swap_product.py").write_text(ns["SWAP_PY_TEMPLATE"]); (d/"run_tests.sh").write_text(RUN_SH); (d/"run_tests.sh").chmod(0o755)
    if arm in "BC": shutil.copytree(O/f"skill_{arm}/test-authoring",d/"skill/test-authoring")
    (d/"brief.md").write_text((O/"prompts"/("writer_noskill.md" if arm=="N" else "writer_skill.md")).read_text().replace("__RUN_DIR__",str(d)))
    (O/"results/snap").mkdir(exist_ok=True); (O/f"results/snap/{rid}.json").write_text(json.dumps(snapshot(repo)))
    rec=dict(run=rid,slot=slot,pr=e["pr"],arm=arm,model=model,rep=int(rep),created=time.strftime("%FT%T"))
    with open(O/"results/runs.jsonl","a") as f: fcntl.flock(f,fcntl.LOCK_EX); f.write(json.dumps(rec)+"\n")
    print(model,rid,flush=True)
if __name__=="__main__":
    with ThreadPoolExecutor(4) as p: list(p.map(one,sys.argv[1:]))
