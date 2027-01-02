"""verify_trees.py SHARD N: compare checkpoint and PR trees with git; prints files that differ from the recorded commit."""
import sys
from lib import *
E=order(); i,n=map(int,sys.argv[1:])
L=[(W/"ckpt"/f"{s}_{h}",E[s]["ckpt"][h]) for s in sorted(E)[:30] for h in("7","14")]+[(W/"pr"/s,E[s]["sha"]) for s in sorted(E)[:30]]
L=L[i::n]
for d,sha in L:
    want={}
    for l in git("ls-tree","-r",sha,"apps","packages").splitlines():
        m,p=l.split("\t",1); mode,t,h=m.split()
        if t=="blob" and mode!="120000" and p.endswith((".ts",".tsx")): want[p]=h
    miss=[p for p in want if not (d/p).is_file()]; ps=[p for p in want if p not in set(miss)]
    r=subprocess.run(["git","hash-object","--no-filters","--stdin-paths"],cwd=d,input="\n".join(ps),capture_output=True,text=True,check=True).stdout.split()
    bad=[p for p,h in zip(ps,r) if want[p]!=h]
    if bad or miss: print(d.name,"differ",bad[:6],"missing",miss[:6],flush=True)
print("shard",i,"checked",len(L),flush=True)
