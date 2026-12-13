#!/usr/bin/env python3
"""Toy model: micro-links -> emergent clique nodes -> tissue links."""
import numpy as np, pandas as pd
from pathlib import Path
from collections import defaultdict
OUT=Path(__file__).resolve().parent
N,STEPS=30,3000
PBASE,DELTA,DECAY,THRESHOLD,CLOSURE_PROB=.14,.22,.9998,.5,.70

def clique_units(W,thr=THRESHOLD):
    A=W>=thr; n=len(W); tris=[]
    for i in range(n):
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
    edge_map={}
    for q,tr in enumerate(tris):
        for e in ((tr[0],tr[1]),(tr[0],tr[2]),(tr[1],tr[2])):
            if e in edge_map: parent[find(q)]=find(edge_map[e])
            else: edge_map[e]=q
    groups=defaultdict(set)
    for q,tr in enumerate(tris): groups[find(q)].update(tr)
    return [np.array(sorted(g),dtype=int) for g in groups.values() if len(g)>=3]

def run(seed=0,tissue_feedback=True,triadic_closure=True):
    rng=np.random.default_rng(seed); W=np.zeros((N,N)); units=[]; rows=[]
    for t in range(1,STEPS+1):
        W*=DECAY
        if t%50==1: units=clique_units(W)
        if triadic_closure and rng.random()<CLOSURE_PROB:
            i=int(rng.integers(N)); neigh=np.where(W[i]>=.25)[0]
            if len(neigh):
                k=int(neigh[rng.integers(len(neigh))])
                cand=np.where((W[k]>=.25)&(np.arange(N)!=i)&(W[i]<THRESHOLD))[0]
                j=int(cand[rng.integers(len(cand))]) if len(cand) else int(rng.integers(N))
            else: j=int(rng.integers(N))
        else: i,j=map(int,rng.integers(N,size=2))
        while j==i: j=int(rng.integers(N))
        ui=next((q for q,g in enumerate(units) if i in g),None)
        uj=next((q for q,g in enumerate(units) if j in g),None)
        p=PBASE
        if ui is not None and ui==uj: p+=.18
        if tissue_feedback and ui is not None and uj is not None and ui!=uj: p+=.10
        if rng.random()<min(.9,p):
            W[i,j]=min(1.5,W[i,j]+DELTA); W[j,i]=W[i,j]
        if t%100==0:
            units=clique_units(W)
            tissue_edges=sum(1 for a in range(len(units)) for b in range(a+1,len(units))
                if np.any(W[np.ix_(units[a],units[b])]>=.2))
            covered=len(set(int(x) for g in units for x in g))/N
            rows.append((t,len(units),covered,max([len(g) for g in units],default=0)/N,
                tissue_edges,int(np.count_nonzero(np.triu(W,1)>=THRESHOLD)),float(W.mean())))
    return pd.DataFrame(rows,columns=["step","emergent_nodes","node_coverage","largest_node_fraction",
        "tissue_edges","strong_links","mean_link_weight"])

def main():
    configs=[("full",True,True),("no_tissue_feedback",False,True),
        ("no_triadic_closure",True,False),("neither",False,False)]
    allruns=[]
    for name,fb,cl in configs:
        for seed in range(10):
            h=run(seed,fb,cl); h["condition"]=name; h["seed"]=seed; allruns.append(h)
    data=pd.concat(allruns,ignore_index=True)
    data.to_csv(OUT/"hierarchical_link_node_tissue_timeseries_2026-12-13.csv",index=False)
    data.groupby("condition").agg(
        emergent_nodes=("emergent_nodes","mean"),
        node_coverage=("node_coverage","mean"),
        largest_node_fraction=("largest_node_fraction","mean"),
        tissue_edges=("tissue_edges","mean"),
        strong_links=("strong_links","mean"),
        mean_link_weight=("mean_link_weight","mean")
    ).reset_index().to_csv(OUT/"hierarchical_link_node_tissue_summary_2026-12-13.csv",index=False)
if __name__=="__main__": main()
