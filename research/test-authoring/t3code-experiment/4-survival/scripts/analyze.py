#!/usr/bin/env python3
"""analyze.py: every number of the report, from runs.csv alone. Percentile bootstrap by PR, 10,000 draws, seed 20261229."""
import csv, random, statistics as st
from pathlib import Path
O=Path(__file__).resolve().parent.parent; R=[{k:(int(v) if v.lstrip("-").isdigit() else v) for k,v in r.items()} for r in csv.DictReader(open(O/"runs.csv"))]
art=lambda r:r["harness_or_overlay_artifact14"]; real=lambda r:r["broken14"]-art(r); share=lambda a,r:a/r["new_tests"] if r["new_tests"] else 0
SW={v["run"] for v in csv.DictReader(open(O/"verdicts.csv")) if "setWatching" in v["why"]}
M={"main: any internals_only break, +14":lambda r:int(r["internals_only14"]>0),
"main, second model's verdicts where it judged (else the judge's)":lambda r:int((r["second_internals14"] if r["second_judged14"] else r["internals_only14"])>0),
"main if S17's changed run status counts as internal (second model's reading) in all runs":lambda r:int(r["internals_only14"]>0 or (r["slot"]=="S17" and real(r)>0)),
"main if S29 breaks that first fail on setWatching count as internal, in all runs":lambda r:int(r["internals_only14"]>0 or r["run"] in SW),
"strict: all breaks internals_only, +14":lambda r:int(0<r["internals_only14"]==real(r)),
"any break except artifacts, +14":lambda r:int(real(r)>0),"any break, +14, no cause":lambda r:int(r["broken14"]>0),"any break, +7, no cause":lambda r:int(r["broken7"]>0),
"share of new tests broken by internals, +14":lambda r:share(r["internals_only14"],r),"share of new tests broken, artifacts excluded, +14":lambda r:share(real(r),r),
"any stub of own service":lambda r:int(r["stub_own_service"]>0),"any new or reconfigured stub of own service":lambda r:int(r["stub_own_service"]>0 or r["own_stub_reconfigured"]>0),"stubs of own services":lambda r:r["stub_own_service"],"stubs of external wrappers":lambda r:r["stub_external_wrapper"],
"stubs of process values":lambda r:r["stub_process_value"],"stubs of external modules":lambda r:r["stub_external"],"ready-made project stubs":lambda r:r["stub_ready"],
"fails on pre-PR code":lambda r:r["fails_before"],"lines added":lambda r:r["lines_added"],"new tests":lambda r:r["new_tests"]}
P=sorted({r["slot"] for r in R}); ALL=P; D=[random.Random(20261229).choices(P,k=len(P)) for _ in range(1)]; g=random.Random(20261229); D=[g.choices(P,k=len(P)) for _ in range(10000)]
def ci(v):
    b=sorted(sum(v[p] for p in d)/len(d) for d in D); return sum(v.values())/len(v),b[249],b[9749],st.pstdev(b)
one={(r["slot"],r["model"],r["arm"]):r for r in R if r["rep"]==1}; f=lambda t:f"{t[0]:8.3f} [{t[1]:7.3f}; {t[2]:7.3f}]"
def table(names):
    for name in names:
        m=M[name]
        print("\n##",name)
        for mod in(["opus"],["neon"],["opus","neon"]):
            a={x:{p:sum(m(one[p,k,x]) for k in mod)/len(mod) for p in P} for x in "CBN"}
            print("+".join(mod).ljust(10),*[f"{x} {f(ci(a[x]))}" for x in "CBN"],sep=" | ")
            for x in "BN":
                d=ci({p:a[x][p]-a["C"][p] for p in P}); up=sum(a[x][p]>a["C"][p] for p in P); dn=sum(a[x][p]<a["C"][p] for p in P)
                print(" "*10,f"{x}-C {f(d)}  PRs up/down/same {up}/{dn}/{len(P)-up-dn}  detectable at 80% power: {2.8*d[3]:.3f}")
print("PRs:",len(P)); table(M)
S=sorted({r["slot"] for r in R if r["internals_ready_setup14"]}); P=[p for p in P if p not in S]; g=random.Random(20261229); D=[g.choices(P,k=len(P)) for _ in range(10000)]
print("\n# WITHOUT PRs where the project's ready test setup broke:",*S,"| PRs left",len(P)); table(["main: any internals_only break, +14","strict: all breaks internals_only, +14","share of new tests broken by internals, +14"])
J=[r for r in R if r["second_judged14"]]; print("\n# runs judged by both models:",len(J))
for x in "CBN":
    q=[r for r in J if r["arm"]==x]; print(x,"runs",len(q),"| internals by judge",sum(r["internals_only14"]>0 for r in q),"| by second model",sum(r["second_internals14"]>0 for r in q),"| same verdict",sum((r["internals_only14"]>0)==(r["second_internals14"]>0) for r in q))
VV=[v for v in csv.DictReader(open(O/"verdicts.csv")) if v["second_cause"]]; n=len(VV); ag=sum(v["cause"]==v["second_cause"] for v in VV); cs=sorted({v[k] for v in VV for k in("cause","second_cause")})
pe=sum(sum(v["cause"]==c for v in VV)*sum(v["second_cause"]==c for v in VV) for c in cs)/n/n if n else 0
print("tests judged by both",n,"agree",ag,"kappa",round((ag/n-pe)/(1-pe),3) if n and pe<1 else None); cc={}
for v in VV: cc[v["cause"],v["second_cause"]]=cc.get((v["cause"],v["second_cause"]),0)+1
for k,m in sorted(cc.items()): print("  ",*k,m)
print("\n# main metric by PR: runs with an internals_only break, opus C B N | neon C B N")
for p in ALL:
    t=[one[p,m,x]["internals_only14"]>0 for m in("opus","neon") for x in "CBN"]
    if any(t): print(p,*["x" if y else "." for y in t[:3]],"|",*["x" if y else "." for y in t[3:]])
P=ALL
print("\n## repeats of C on 10 PRs")
rep=[r for r in R if r["rep"]==2]
for n in("main: any internals_only break, +14","any break, +14, no cause","any stub of own service","fails on pre-PR code"):
    x=[(M[n](one[r["slot"],r["model"],"C"]),M[n](r)) for r in rep]; print(n,"| agree",sum(a==b for a,b in x),"of",len(x),"| first",sum(a for a,_ in x),"| repeat",sum(b for _,b in x))
print("\n## totals"); 
for k in R[0]:
    if k.endswith("14"): print(k,"tests",sum(r[k] for r in R),"runs",sum(r[k]>0 for r in R))
