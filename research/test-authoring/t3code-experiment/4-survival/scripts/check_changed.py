"""Recompute, from saved files, which existing tests each graded run changed; list the runs whose grade differs."""
from grade import *
for p in sorted((O/"results/graded").glob("*.json")):
    d=json.loads(p.read_text()); e=E[d["slot"]]; ch=set(); tests={}; before=set()
    raw=O/"results/raw"/d["run"]
    for tag,store in (("after",tests),("before",None)):
        for f in raw.glob(tag+".*.json"):
            for tr in json.loads(f.read_text())["testResults"]:
                k=tr["name"].split("/repo/",1)[-1]
                for a in tr["assertionResults"]:
                    if store is None: before.add((k,a["fullName"]))
                    else: store[(k,a["fullName"])]=a["status"]
    snap=json.loads((O/f"results/snap/{d['run']}.json").read_text())
    for k in d["test_files"]:
        if not RUNNABLE.search(k) or k not in snap: continue
        for rev in(e["sha"],e["parent"]):
            b=git("show",f"{rev}:{k}",ok=True,raw=True)
            if b is not None and hashlib.sha1(b).hexdigest()==snap[k]: pre=b
        f=raw/"files"/k; ch|={(k,n) for n in touched(f,pre.decode(),f.read_text(),[n for g,n in tests if g==k and (g,n) in before])}
    new=sorted(k for k in tests if (k not in before or k in ch) and tests[k]=="passed")
    if [list(x) for x in new]!=d["new_names"]: print(d["run"],d["slot"],len(d["new_names"]),"->",len(new))
