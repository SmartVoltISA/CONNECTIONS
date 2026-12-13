#!/usr/bin/env python3
"""Node death and new-node birth in a hierarchical tissue graph."""
import numpy as np, pandas as pd
from pathlib import Path
from collections import defaultdict
OUT=Path(__file__).resolve().parent
N=30; STEPS=3600; DAMAGE_STEP=1800

def clique_units(W,thr=.5):
    A=W>=thr; tris=[]
    for i in range(len(W)):
        js=np.where(A[i,i+1:])[0]+i+1
        for q,j in enumerate(js):
            for k in js[q+1:]:
                if A[j,k]: tris.append((i,j,k))
    if not tris: return []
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
    return [set(g) for g in groups.values() if len(g)>=3]

def metrics(W):
    units=clique_units(W)
    te=sum(1 for a in range(len(units)) for b in range(a+1,len(units))
           if any(W[i,j]>=.2 for i in units[a] for j in units[b]))
    covered=set().union(*units) if units else set()
    return units,len(units),len(covered)/len(W),te

def simulate(seed,mode):
    rng=np.random.default_rng(seed); W=np.zeros((N,N)); rows=[]; old_units=[]; target=set()
    for t in range(1,STEPS+1):
        if not (t>=DAMAGE_STEP and mode=="frozen"): W*=.9998
        if t%50==1: units=clique_units(W)
        if t==DAMAGE_STEP:
            units=clique_units(W); old_units=[set(g) for g in units]
            if units:
                target=max(units,key=len)
                for i in target:
                    for j in target:
                        if i<j and W[i,j]>=.5: W[i,j]=W[j,i]=0
        if t%50==1: units=clique_units(W)
        if t<DAMAGE_STEP or mode!="frozen":
            if rng.random()<.70:
                if t<DAMAGE_STEP or mode=="full":
                    i=int(rng.integers(N)); neigh=np.where(W[i]>=.25)[0]
                    if len(neigh):
                        k=int(neigh[rng.integers(len(neigh))])
                        cand=np.where((W[k]>=.25)&(np.arange(N)!=i)&(W[i]<.5))[0]
                        j=int(cand[rng.integers(len(cand))]) if len(cand) else int(rng.integers(N))
                    else: j=int(rng.integers(N))
                else: i,j=map(int,rng.integers(N,size=2))
                while j==i: j=int(rng.integers(N))
                ui=next((q for q,g in enumerate(units) if i in g),None)
                uj=next((q for q,g in enumerate(units) if j in g),None)
                p=.14+(.18 if ui is not None and ui==uj else 0)+(.10 if ui is not None and uj is not None and ui!=uj else 0)
                if rng.random()<min(.9,p): W[i,j]=min(1.5,W[i,j]+.22); W[j,i]=W[i,j]
        if t%100==0:
            units,num,cov,te=metrics(W); old_best=[]; target_j=[]; target_overlap=[]
            for g in units:
                old_best.append(max((len(old&g)/len(old|g) for old in old_units),default=0))
                target_j.append(len(target&g)/len(target|g) if target else 0)
                target_overlap.append(len(target&g)/len(target) if target else 0)
            rows.append((t,num,cov,te,sum(v<.25 for v in old_best),sum(v>=.50 for v in old_best),
                sum(v>=.50 for v in target_j),np.mean(old_best) if old_best else 0,
                max(target_overlap,default=0)))
    return pd.DataFrame(rows,columns=["step","nodes","coverage","tissue_edges","new_location_nodes",
        "old_like_nodes","target_site_rebuilt_nodes","mean_best_old_jaccard","max_target_member_recovery"])

def main():
    modes=["full","no_closure","frozen"]; frames=[]
    for mode in modes:
        for seed in range(30):
            h=simulate(seed,mode); h["post_mode"]=mode; h["seed"]=seed; frames.append(h)
    data=pd.concat(frames,ignore_index=True)
    data.to_csv(OUT/"hierarchical_tissue_node_birth_timeseries_2026-12-13.csv",index=False)
    summary=data[data.step==STEPS].groupby("post_mode").agg(
        nodes=("nodes","mean"),coverage=("coverage","mean"),tissue_edges=("tissue_edges","mean"),
        new_location_nodes=("new_location_nodes","mean"),old_like_nodes=("old_like_nodes","mean"),
        target_site_rebuilt_nodes=("target_site_rebuilt_nodes","mean"),
        mean_old_jaccard=("mean_best_old_jaccard","mean"),
        target_member_recovery=("max_target_member_recovery","mean")).reset_index()
    summary.to_csv(OUT/"hierarchical_tissue_node_birth_summary_2026-12-13.csv",index=False)
    print(summary.to_string(index=False))
if __name__=="__main__": main()
