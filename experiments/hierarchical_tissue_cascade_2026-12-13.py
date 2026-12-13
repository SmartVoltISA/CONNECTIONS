#!/usr/bin/env python3
"""Hierarchical tissue: isolation, cascade damage and adaptive repair."""
import numpy as np, pandas as pd
from collections import defaultdict
from pathlib import Path
OUT=Path(__file__).resolve().parent
N,STEPS,DAMAGE=30,3000,1800

def nodes(W,thr=.5):
    A=W>=thr; triangles=[]
    for i in range(len(W)):
        js=np.where(A[i,i+1:])[0]+i+1
        for q,j in enumerate(js):
            for k in js[q+1:]:
                if A[j,k]: triangles.append((i,j,k))
    if not triangles: return []
    parent=list(range(len(triangles)))
    def root(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    seen={}
    for q,tr in enumerate(triangles):
        for e in ((tr[0],tr[1]),(tr[0],tr[2]),(tr[1],tr[2])):
            if e in seen: parent[root(q)]=root(seen[e])
            else: seen[e]=q
    groups=defaultdict(set)
    for q,tr in enumerate(triangles): groups[root(q)].update(tr)
    return [set(g) for g in groups.values() if len(g)>=3]

def metrics(W):
    gs=nodes(W)
    tissue=sum(any(W[i,j]>=.2 for i in a for j in b)
               for q,a in enumerate(gs) for b in gs[q+1:])
    covered=set().union(*gs) if gs else set()
    return len(gs),len(covered)/len(W),tissue,int(np.count_nonzero(np.triu(W,1)>=.5)),gs

def run(seed,damage,policy):
    rng=np.random.default_rng(seed); W=np.zeros((N,N)); rows=[]; old=[]
    for t in range(1,STEPS+1):
        if not (t>=DAMAGE and policy=="frozen"): W*=.9998
        if t==DAMAGE:
            gs=nodes(W); old=[set(g) for g in gs]
            if damage=="remove_internal_keep_external" and gs:
                g=max(gs,key=len); es=[(W[i,j],i,j) for i in g for j in g if i<j and W[i,j]>=.5]
                if es:
                    _,i,j=max(es); W[i,j]=W[j,i]=0
            elif damage=="isolate_node" and gs:
                for i in max(gs,key=len):
                    for j in range(N):
                        if j not in max(gs,key=len) and i!=j: W[i,j]=W[j,i]=0
            elif damage=="cascade_node" and gs:
                for i in max(gs,key=len): W[i,:]=0; W[:,i]=0
            elif damage=="damage_tissue_25pct":
                es=np.argwhere(np.triu(W,1)>=.2)
                if len(es):
                    chosen=es[rng.choice(len(es),max(1,int(.25*len(es))),replace=False)]
                    for i,j in chosen: W[i,j]=W[j,i]=0
        gs=nodes(W)
        if (t<DAMAGE or policy=="adaptive") and rng.random()<.70:
            i=int(rng.integers(N)); ns=np.where(W[i]>=.25)[0]
            if len(ns):
                k=int(ns[rng.integers(len(ns))]); cand=np.where((W[k]>=.25)&(np.arange(N)!=i)&(W[i]<.5))[0]
                j=int(cand[rng.integers(len(cand))]) if len(cand) else int(rng.integers(N))
            else: j=int(rng.integers(N))
            while j==i: j=int(rng.integers(N))
            ui=next((q for q,g in enumerate(gs) if i in g),None)
            uj=next((q for q,g in enumerate(gs) if j in g),None)
            p=.14+(.18 if ui is not None and ui==uj else 0)+(.10 if ui is not None and uj is not None and ui!=uj else 0)
            if rng.random()<min(.9,p): W[i,j]=min(1.5,W[i,j]+.22); W[j,i]=W[i,j]
        if t%100==0:
            nn,cov,te,sl,gs=metrics(W)
            ident=[max((len(a&b)/len(a|b) for b in gs),default=0) for a in old]
            rows.append((t,nn,cov,te,sl,float(np.mean(ident)) if ident else np.nan))
    return pd.DataFrame(rows,columns=["step","nodes","coverage","tissue_edges","strong_links","identity"])

def main():
    modes=["sham","remove_internal_keep_external","isolate_node","cascade_node","damage_tissue_25pct"]
    policies=["adaptive","no_new_links_decay","frozen"]; frames=[]
    for m in modes:
        for p in policies:
            for seed in range(20):
                d=run(seed,m,p); d["mode"]=m; d["post_policy"]=p; d["seed"]=seed; frames.append(d)
    data=pd.concat(frames,ignore_index=True)
    data.to_csv(OUT/"hierarchical_tissue_cascade_timeseries_2026-12-13.csv",index=False)
    data[data.step==3000].groupby(["mode","post_policy"]).agg(
        nodes=("nodes","mean"),coverage=("coverage","mean"),tissue_edges=("tissue_edges","mean"),
        strong_links=("strong_links","mean"),identity=("identity","mean")).reset_index().to_csv(
        OUT/"hierarchical_tissue_cascade_summary_2026-12-13.csv",index=False)
if __name__=="__main__": main()
