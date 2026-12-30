#!/usr/bin/env python3
"""analyze.py: every number of the report from runs.csv and flags.csv. Resampling unit: pull request (= set)."""
import csv, itertools, random, statistics as st
from pathlib import Path
O=Path(__file__).resolve().parent.parent; R=list(csv.DictReader(open(O/"runs.csv"))); F=list(csv.DictReader(open(O/"flags.csv")))
mean=lambda v:sum(v)/len(v) if v else float("nan"); REV=("opus","neon")
def boot(d,n=10000):
    rnd=random.Random(20261230); v=sorted(mean([rnd.choice(d) for _ in d]) for _ in range(n)); return v[int(.025*n)],v[int(.975*n)-1]
def flip(d):
    s=abs(sum(d)); c=list(itertools.product((1,-1),repeat=len(d))) if len(d)<=16 else []; return mean([abs(sum(a*b for a,b in zip(d,x)))>=s-1e-12 for x in c])
def table(title,sel,col="pins"):
    print(f"\n## {title} ({col})\nreviewer | tests R0 | tests R1 | sets any R0 | sets any R1 | mean share per set R0 | R1 | R1-R0 per set [95% CI], sign-flip p")
    for rev in(*REV,"both"):
        rs=REV if rev=="both" else(rev,); g={}
        for f in F:
            if f["rep"]=="1" and f["reviewer"] in rs and sel(f): g.setdefault((f["arm"],f["set"]),[]).append(int(f[col]))
        sets=sorted({k[1] for k in g}); a={x:[g[x,s] for s in sets] for x in("R0","R1")}; t=lambda x:f"{sum(map(sum,a[x]))}/{sum(map(len,a[x]))}"
        m={x:[mean(v) for v in a[x]] for x in a}; d=[q-p for p,q in zip(m["R0"],m["R1"])]; lo,hi=boot(d)
        anyn=lambda x:f"{sum(any(int(f[col]) for f in F if f['rep']=='1' and f['reviewer']==r and f['arm']==x and f['set']==s and sel(f)) for r in rs for s in sets)}/{len(sets)*len(rs)}"
        print(rev,"|",t("R0"),"|",t("R1"),"|",anyn("R0"),"|",anyn("R1"),"|",f"{mean(m['R0']):.1%} | {mean(m['R1']):.1%} | {mean(d):+.1%} [{lo:+.1%}; {hi:+.1%}] p={flip(d):.3f} n={len(d)}")
kind={r["set"]:r["kind"] for r in R}
at=lambda k:lambda f:f[k] in("assertion","timing")
for c in("pins","pins_substantive"): table("1. Broken by assertion or timing",at("sort"),c)
table("1a. assertion only",lambda f:f["sort"]=="assertion"); table("1b. timing only",lambda f:f["sort"]=="timing"); table("1c. second model's sort",at("sort_second")); table("Setup breakages",lambda f:f["sort"]=="setup")
for c in("pins","pins_substantive"):
    table("2. Did not break, broken sets",lambda f:f["broken14"]=="0" and kind[f["set"]]=="broken",c); table("2. Did not break, quiet sets",lambda f:kind[f["set"]]=="quiet",c); table("2. Did not break, all sets",lambda f:f["broken14"]=="0",c)
print("\n## per set, first run: flagged/tests, main tests then unbroken tests"); print("set | "+" | ".join(f"{r} {a}" for r in REV for a in("R0","R1")))
for s in sorted(kind,key=lambda s:(kind[s],s)):
    c=[]
    for r in REV:
        for a in("R0","R1"):
            q=[f for f in F if (f["set"],f["reviewer"],f["arm"],f["rep"])==(s,r,a,"1")]; h=lambda L:f"{sum(int(f['pins']) for f in L)}/{len(L)}"
            c.append(h([f for f in q if at("sort")(f)])+" "+h([f for f in q if f["broken14"]=="0"]))
    print(s,"|"," | ".join(c))
print("\n## 3, 4. per report, first run: mean R0, R1, difference by set [95% CI]")
for col in("other_substantive","other_all","pins_substantive","pins_all","words","seconds","output_tokens","input_tokens","cached_tokens","cost_usd"):
    for rev in REV:
        v={(r["arm"],r["set"]):float(r[col]) for r in R if r["rep"]=="1" and r["reviewer"]==rev and r[col]!=""}
        if not v: continue
        ss=sorted({k[1] for k in v}); d=[v["R1",s]-v["R0",s] for s in ss]; lo,hi=boot(d); print(col,rev,f"{mean([v['R0',s] for s in ss]):.2f} {mean([v['R1',s] for s in ss]):.2f} {mean(d):+.2f} [{lo:+.2f}; {hi:+.2f}]")
print("\n## repeats: flagged main tests, run 1 vs run 2"); 
for s in sorted({r["set"] for r in R if r["rep"]=="2"}):
    for rev in REV:
        for a in("R0","R1"):
            q={p:{f["test"] for f in F if (f["set"],f["reviewer"],f["arm"],f["rep"])==(s,rev,a,p) and int(f["pins"])} for p in"12"}; m={f["test"] for f in F if f["set"]==s and at("sort")(f)}
            print(s,rev,a,"main",len(q["1"]&m),len(q["2"]&m),"of",len(m),"| any test",len(q["1"]),len(q["2"]),"shared",len(q["1"]&q["2"]))
G=[f for f in F if f["pins_second_grader"]!=""]
if G:
    a=[int(f["pins"]) for f in G]; b=[int(f["pins_second_grader"]) for f in G]; po=mean([x==y for x,y in zip(a,b)]); pe=mean(a)*mean(b)+(1-mean(a))*(1-mean(b)); print("\n## graders:",len({f['id'] for f in G}),"reports,",len(G),"tests; agree",f"{po:.1%}","kappa",f"{(po-pe)/(1-pe):.2f}" if pe<1 else "n/a","| both",sum(x&y for x,y in zip(a,b)),"first only",sum(x>y for x,y in zip(a,b)),"second only",sum(x<y for x,y in zip(a,b)))
