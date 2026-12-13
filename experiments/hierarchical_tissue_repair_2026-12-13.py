#!/usr/bin/env python3
"""Damage/recovery experiment: links -> clique-nodes -> tissue."""
import numpy as np, pandas as pd
from pathlib import Path
from collections import defaultdict
OUT=Path(__file__).resolve().parent
N,STEPS,DAMAGE_STEP=30,3000,1800

def clique_units(W,thr=.5):
    A=W>=thr; tris=[]
    for i in range(len(W)):
        js=np.where(A[i,i+1:])[0]+i+1
        for q,j in enumerate(js):
            for k in js[q+1:]:
                if A[j,k]: tris.append((i,j,k))
    if not tris:return []
    parent=list(range(len(tris)))
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    em={}
    for q,tr in enumerate(tris):
        for e in ((tr[0],tr[1]),(tr[0],tr[2]),(tr[1],tr[2])):
            if e in em: parent[find(q)]=find(em[e])
            else: em[e]=q
    groups=defaultdict(set)
    for q,tr in enumerate(tris): groups[find(q)].update(tr)
    return [np.array(sorted(g),int) for g in groups.values() if len(g)>=3]

def run(seed,condition):
    rng=np.random.default_rng(seed); W=np.zeros((N,N)); units=[]; rows=[]
    for t in range(1,STEPS+1):
        W*=.9998
        if t%50==1: units=clique_units(W)
        if t==DAMAGE_STEP:
            units=clique_units(W)
            if condition=="remove_one_internal_link":
                es=[(W[i,j],int(i),int(j)) for g in units for a,i in enumerate(g) for j in g[a+1:] if W[i,j]>=.5]
                if es:
                    _,i,j=max(es); W[i,j]=W[j,i]=0
            elif condition=="remove_one_node" and units:
                g=max(units,key=len)
                for a,i in enumerate(g):
                    for j in g[a+1:]: W[i,j]=W[j,i]=0
            elif condition=="remove_tissue_bridge" and len(units)>=2:
                es=[(W[i,j],int(i),int(j)) for a in range(len(units)) for b in range(a+1,len(units)) for i in units[a] for j in units[b] if W[i,j]>=.2]
                if es:
                    _,i,j=max(es); W[i,j]=W[j,i]=0
            elif condition=="damage_tissue_25pct":
                es=np.argwhere(np.triu(W,1)>=.2)
                if len(es):
                    take=es[rng.choice(len(es),max(1,int(.25*len(es))),replace=False)]
                    for i,j in take: W[i,j]=W[j,i]=0
        if t%50==1: units=clique_units(W)
        if rng.random()<.70:
            i=int(rng.integers(N)); ns=np.where(W[i]>=.25)[0]
            if len(ns):
                k=int(ns[rng.integers(len(ns))]); cand=np.where((W[k]>=.25)&(np.arange(N)!=i)&(W[i]<.5))[0]
                j=int(cand[rng.integers(len(cand))]) if len(cand) else int(rng.integers(N))
            else:j=int(rng.integers(N))
        else:i,j=map(int,rng.integers(N,size=2))
        while j==i:j=int(rng.integers(N))
        ui=next((q for q,g in enumerate(units) if i in g),None)
        uj=next((q for q,g in enumerate(units) if j in g),None)
        p=.14+(.18 if ui is not None and ui==uj else 0)+(.10 if ui is not None and uj is not None and ui!=uj else 0)
        if rng.random()<min(.9,p):W[i,j]=W[j,i]=min(1.5,W[i,j]+.22)
        if t%100==0:
            units=clique_units(W)
            te=sum(1 for a in range(len(units)) for b in range(a+1,len(units)) if np.any(W[np.ix_(units[a],units[b])]>=.2))
            cov=len(set(int(x) for g in units for x in g))/N
            rows.append((t,len(units),cov,te,int(np.count_nonzero(np.triu(W,1)>=.5))))
    return pd.DataFrame(rows,columns=["step","nodes","coverage","tissue_edges","strong_links"])

def main():
    conds=["sham","remove_one_internal_link","remove_one_node","remove_tissue_bridge","damage_tissue_25pct"]
    frames=[]
    for c in conds:
        for seed in range(10):
            h=run(seed,c); h["condition"]=c; h["seed"]=seed; frames.append(h)
    data=pd.concat(frames,ignore_index=True)
    data.to_csv(OUT/"hierarchical_tissue_repair_timeseries_2026-12-13.csv",index=False)
    data[data.step==3000].groupby("condition").mean(numeric_only=True).to_csv(OUT/"hierarchical_tissue_repair_summary_2026-12-13.csv")
    print(data[data.step==3000].groupby("condition").mean(numeric_only=True))
if __name__=="__main__":main()
