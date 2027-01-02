#!/usr/bin/env python3
"""selfcheck.py: 12 random break verdicts (seed 20261229) beside the raw Vitest reports they rest on."""
import csv, random
from lib import *
key=json.loads((O/"results/case_key.json").read_text()); R=list(csv.DictReader(open(O/"verdicts.csv")))
for v in random.Random(20261229).sample(R,12):
    f,n=key[v["case"]]["tests"][int(v["test"][1:])-1]; raw=O/"results/raw"/v["run"]; print(f"\n### {v['case']} {v['test']} {v['cause']} ({v['confidence']}) {v['commit']}\n{f}\n{n}\nJudge: {v['why']}")
    for p in ("after","A1","B1","A2","B2","C1","C2"):
        for j in raw.glob(f"{p if p=='after' else 'd14_'+p}.*.json"):
            for tr in json.loads(j.read_text())["testResults"]:
                if not tr["name"].endswith("/"+f): continue
                hit=[a for a in tr["assertionResults"] if a["fullName"]==n]
                m=hit[0]["status"]+" | "+" ".join("\n".join(hit[0].get("failureMessages") or []).split())[:330] if hit else "test absent; file "+tr["status"]+": "+(tr.get("message") or "")[:200]
                print(f"  {p}: {m}")
