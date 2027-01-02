#!/usr/bin/env python3
"""q.py [done RUN...] [start RUN...]: bookkeeping of the writer queue; prints the next runs in random order."""
import sys, random
from lib import *
D=O/"results/done.txt"; T=O/"results/started.txt"; T.touch(); mode=None
for a in sys.argv[1:]:
    if a in("done","start"): mode=D if a=="done" else T
    elif a not in mode.read_text().split(): mode.open("a").write(a+"\n")
done,st=set(D.read_text().split()),set(T.read_text().split())
R=[json.loads(l) for l in open(O/"results/runs.jsonl")]
R.sort(key=lambda r:(0 if r["slot"] in("S01","S02","S03","S04") else 1,hashlib.sha1(r["run"].encode()).hexdigest()))
live=[r for r in R if r["run"] in st-done]; w=[r for r in R if r["run"] not in st|done]
print("done",len(done),"live",len(live),"waiting",len(w),machine())
for m in("opus","neon"): print(m,"live",sum(r["model"]==m for r in live),"next:"," ".join(r["run"] for r in w if r["model"]==m)[:60])
