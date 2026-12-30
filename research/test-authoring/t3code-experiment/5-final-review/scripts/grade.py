#!/usr/bin/env python3
"""grade.py GRADER ID...: grade reports one at a time in the jail. The grader sees neither the arm nor the outcome of a test, and item names are masked."""
import csv, json, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from review import O, T, run
G=sys.argv[1]; RUNS={json.loads(l)["id"]:json.loads(l) for l in open(O/"results/runs.jsonl")}; SETS={x["set"]:x for x in json.loads((O/"data/sets.json").read_text())}
TESTS={}
for r in csv.DictReader(open(O/"data/tests.csv")): TESTS.setdefault(r["set"],[]).append(r)
RAW=Path("/home/t3/research/2026-12-29-test-survival/results/raw")
def mask(t):
    t=re.sub(r"(?i)(item\s*)?3b\s*[:.—–-]*\s*(what each test observes)?","item ",t); t=re.sub(r"(?i)what each test observes","item",t)
    return re.sub(r"(?i)\bitem\s+\d\w?\b","item",t)
def one(rid):
    r=RUNS[rid]; out=O/f"results/grades/{rid}.{G}.json"
    if out.exists(): return
    for _ in range(2):
        d=T/"grade"/f"{rid}-{G}"; shutil.rmtree(d,ignore_errors=True); (d/"repo").mkdir(parents=True)
        (d/"report.md").write_text(mask((O/f"results/reviews/{rid}.md").read_text()))
        (d/"tests.md").write_text("".join(f"- {t['test']} | `{t['file']}` | {t['name']}\n" for t in TESTS[r["set"]]))
        shutil.copytree(RAW/SETS[r["set"]]["run"]/"files",d/"tests",ignore=shutil.ignore_patterns("*.diff"))
        rc,sec=run(d,G,(O/"prompts/grader.md").read_text(),O/f"results/streams/grade-{rid}-{G}.jsonl",900)
        try:
            g=json.loads((d/"out.json").read_text()); ids={t["test"] for t in TESTS[r["set"]]}
            assert all(f["kind"] in("pins internals","other") and set(f["tests"])<=ids for f in g["findings"])
            out.write_text(json.dumps(g,indent=1)); print(rid,G,len(g["findings"]),sec,flush=True); return
        except Exception as e: print(rid,G,"retry",rc,sec,repr(e)[:200],flush=True)
with ThreadPoolExecutor(8) as p: list(p.map(one,sys.argv[2:]))
