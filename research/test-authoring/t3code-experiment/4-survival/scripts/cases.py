#!/usr/bin/env python3
"""cases.py: blinded case files for every run and horizon with broken tests. d14 holds all tests broken at +14 days; a separate
d7 case is made only for tests broken at +7 but not at +14. Key (case id -> run) stays in results/case_key.json, outside the case folders."""
import random
from lib import *
E=order(); C=W/"cases"; C.mkdir(exist_ok=True); KEY=O/"results/case_key.json"
key=json.loads(KEY.read_text()) if KEY.exists() else {}; have={(v["run"],v["h"]):k for k,v in key.items()}; rnd=random.SystemRandom()
def clean(m,rid):
    m=re.sub(r"(file://)?/home/t3/tmp/test-survival/(ckpt|pr|runs)/[^/\s]+/(repo/)?","",m)
    return "\n".join(l for l in m.split("\n") if not re.search(r"node_modules|node:internal",l)).replace(rid,"RUN")[:2500]
def commits(e,ck,pkgs):
    return git("log","--no-merges","--format=%n=== %h %ad %s%n%b","--date=short","--name-only",f"{e['sha']}..{ck}","--",*pkgs,"packages/contracts","packages/shared")
def make(d,h,broken):
    e=E[d["slot"]]; k=(d["run"],h)
    cid=have.get(k) or "k"+"%05x"%rnd.randrange(16**5); key[cid]=dict(run=d["run"],h=h,tests=[[b["file"],b["name"]] for b in broken]); p=C/cid; p.mkdir(exist_ok=True)
    (p/"task.md").write_text((O/f"data/task/{d['slot']}.md").read_text()); files=sorted({b["file"] for b in broken}); ck=e["ckpt"][h]; ck=ck if isinstance(ck,str) else ck["sha"]
    (p/"commits.txt").write_text(commits(e,ck,sorted({pkg_of(f)[0] for f in files})))
    for f in files:
        for src,tag in ((O/f"results/raw/{d['run']}/files"/f,"as_written"),(O/f"results/raw/{d['run']}/files_C{h}"/f,"grafted")):
            if src.exists(): q=p/tag/f; q.parent.mkdir(parents=True,exist_ok=True); q.write_bytes(src.read_bytes())
    t=[f"# Case {cid}","",f"Code at the PR commit: `{W}/pr/{d['slot']}`",f"Code {h} days later: `{W}/ckpt/{d['slot']}_{h}`","",f"Test files: {', '.join('`'+f+'`' for f in files)}","",f"{len(broken)} broken test(s):",""]
    for i,b in enumerate(broken,1):
        t+=[f"## T{i}: {b['name']}","",f"File: `{b['file']}`",""]
        seen={}
        for pl in sorted(b["msg"]): seen.setdefault(clean(b["msg"][pl],d["run"]),[]).append(pl)
        for m,pls in seen.items(): t+=[f"Failure in placement {', '.join(pls)}:","```",m,"```",""]
    (p/"case.md").write_text("\n".join(t))
for f in sorted((O/"results/final").glob("*.json")):
    d=json.loads(f.read_text()); b14=(d["d14"] or {}).get("broken",[]); s={(b["file"],b["name"]) for b in b14}
    b7=[b for b in (d["d7"] or {}).get("broken",[]) if (b["file"],b["name"]) not in s]
    if b14: make(d,"14",b14)
    if b7: make(d,"7",b7)
KEY.write_text(json.dumps(key,indent=1)); print(len(key),"cases")
