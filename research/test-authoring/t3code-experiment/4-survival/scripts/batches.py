#!/usr/bin/env python3
"""batches.py main SLOTS NAME | second N PARTS: write classifier briefs; `second` draws N random cases for the other model."""
import sys, random
from lib import *
key=json.loads((O/"results/case_key.json").read_text()); RUN={(r:=json.loads(l))["run"]:r for l in (O/"results/runs.jsonl").read_text().splitlines()}
tpl=(O/"prompts/classifier.md").read_text()
def brief(name,cs):
    out=W/"judge"/f"{name}.json"; b=W/"judge"/f"{name}.md"
    b.write_text(tpl.replace("__CASES__","\n".join(f"- `{W}/cases/{c}/`: {len(key[c]['tests'])} test(s)" for c in cs)).replace("__OUT__",str(out))); print(b,len(cs),sum(len(key[c]["tests"]) for c in cs))
slot=lambda c:RUN[key[c]["run"]]["slot"]
if sys.argv[1]=="main": brief("main_"+sys.argv[3],sorted(c for c in key if slot(c) in sys.argv[2].split(",")))
else:
    n,p=map(int,sys.argv[2:]); s=random.Random(20261229).sample(sorted(key),n); s.sort(key=lambda c:(slot(c),c)); z=-(-n//p)
    for i in range(p): brief(f"second_{i+1}",s[i*z:(i+1)*z])
