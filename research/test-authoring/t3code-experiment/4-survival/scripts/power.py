#!/usr/bin/env python3
"""Minimal detectable B-C difference in the share of (PR, model) cells with an internals-only break at +14 days.
Model: PR effect and PR-by-model effect on the logit scale, 30 PRs x 2 models; test: 95% interval of the mean per-PR difference excludes 0."""
import numpy as np
rng=np.random.default_rng(20261229)
sig=lambda x:1/(1+np.exp(-x))
def shift(p,sd):
    z=rng.normal(0,sd,200000); lo,hi=-9,9
    for _ in range(50):
        m=(lo+hi)/2
        if sig(m+z).mean()<p: lo=m
        else: hi=m
    return m
def power(pc,pb,sd,models,n=30,sims=8000):
    a,b=shift(pc,sd),shift(pb,sd); s=sd/np.sqrt(2)
    u=rng.normal(0,s,(sims,n,1))+rng.normal(0,s,(sims,n,models))
    d=((rng.random(u.shape)<sig(b+u)).astype(int)-(rng.random(u.shape)<sig(a+u))).mean(2)
    m,se=d.mean(1),d.std(1,ddof=1)/np.sqrt(n)
    return (np.abs(m)>1.96*np.where(se>0,se,9)).mean()
if __name__=="__main__":
    print("control rate, spread sd, scope: smallest drop seen with 80% power (power of a halving)")
    for pc in (.15,.24,.35,.5):
        for sd in (1.5,3):
            for models,name in ((2,"both models"),(1,"one model")):
                g=next((k for k in range(2,int(pc*100)) if power(pc,pc-k/100,sd,models)>=.8),None)
                print(f"{pc:.2f} {sd} {name}: {'%d pp'%g if g else 'none, even a drop to 0'} ({power(pc,pc/2,sd,models):.0%})")
