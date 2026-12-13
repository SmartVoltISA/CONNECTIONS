#!/usr/bin/env python3
"""Density-matched comparison of triadic closure and random linking."""
import numpy as np, pandas as pd
from pathlib import Path
from collections import defaultdict
OUT=Path(__file__).resolve().parent
N=60; TARGET_STRONG=200; SEEDS=40; MAX_UPDATES=12000

def units(W,thr=.5):
 A=W>=thr;tris=[]
 for i in range(len(W)):
  js=np.where(A[i,i+1:])[0]+i+1
  for q,j in enumerate(js):
   for k in js[q+1:]:
    if A[j,k]:tris.append((i,j,k))
 if not tris:return []
 p=list(range(len(tris)))
 def f(x):
  while p[x]!=x:p[x]=p[p[x]];x=p[x]
  return x
 own={}
 for q,tr in enumerate(tris):
  for e in ((tr[0],tr[1]),(tr[0],tr[2]),(tr[1],tr[2])):
   if e in own:p[f(q)]=f(own[e])
   else:own[e]=q
 gs=defaultdict(set)
 for q,tr in enumerate(tris):gs[f(q)].update(tr)
 return [set(g) for g in gs.values() if len(g)>=3]

def initial(seed):
 rng=np.random.default_rng(seed);W=np.zeros((N,N));mods=[set(range(m*5,(m+1)*5)) for m in range(6)]
 for g in mods:
  for i in g:
   for j in g:
    if i<j:W[i,j]=W[j,i]=.72
 for a in range(5):
  i=min(mods[a]);j=min(mods[a+1]);W[i,j]=W[j,i]=.32
 for i in range(N):
  for j in range(i+1,N):
   if W[i,j]==0 and rng.random()<.025:W[i,j]=W[j,i]=.24
 target=set(mods[0])
 for i in target:
  for j in target:
   if i<j:W[i,j]=W[j,i]=0
 return W,target

def pair(W,rng,mode):
 n=len(W)
 if mode=="closure":
  for _ in range(30):
   i=int(rng.integers(n));ns=np.where((W[i]>=.2)&(np.arange(n)!=i))[0]
   if len(ns):
    k=int(rng.choice(ns));cs=np.where((W[k]>=.2)&(np.arange(n)!=i)&(W[i]<.5))[0]
    if len(cs):
     j=int(rng.choice(cs))
     if i!=j:return min(i,j),max(i,j)
 e=np.argwhere(np.triu(W,1)<.5);return tuple(map(int,e[int(rng.integers(len(e)))]))

def measure(W,old,target):
 gs=units(W);tissue=sum(1 for a in range(len(gs)) for b in range(a+1,len(gs)) if any(W[i,j]>=.2 for i in gs[a] for j in gs[b]))
 cov=set().union(*gs) if gs else set();best=[max((len(o&g)/len(o|g) for o in old),default=0) for g in gs];tj=[len(target&g)/len(target|g) for g in gs];strong=int(np.count_nonzero(np.triu(W,1)>=.5))
 return dict(nodes=len(gs),coverage=len(cov)/len(W),tissue_edges=tissue,strong_links=strong,largest_node_fraction=max((len(g)/len(W) for g in gs),default=0),mean_node_size=float(np.mean([len(g) for g in gs])) if gs else 0,new_location_nodes=sum(x<.25 for x in best),target_rebuilt_nodes=sum(x>=.5 for x in tj),edge_density=2*strong/(len(W)*(len(W)-1)))

def run(seed,mode):
 W,target=initial(seed);old=units(W);rng=np.random.default_rng(seed+(3000 if mode=="closure" else 4000));steps=0
 while steps<MAX_UPDATES and np.count_nonzero(np.triu(W,1)>=.5)<TARGET_STRONG:
  W*=.99995;i,j=pair(W,rng,mode);W[i,j]=min(1.5,W[i,j]+.22);W[j,i]=W[i,j];steps+=1
 r=measure(W,old,target);r.update(mode=mode,seed=seed,updates_required=steps);return r

def main():
 d=pd.DataFrame([run(s,m) for m in ["closure","random"] for s in range(SEEDS)])
 d.to_csv(OUT/"density_matched_closure_vs_random_2026-12-13.csv",index=False)
 sm=d.groupby("mode").agg(updates_required=("updates_required","mean"),final_strong_links=("strong_links","mean"),nodes=("nodes","mean"),coverage=("coverage","mean"),tissue_edges=("tissue_edges","mean"),largest_node_fraction=("largest_node_fraction","mean"),mean_node_size=("mean_node_size","mean"),new_location_nodes=("new_location_nodes","mean"),target_rebuilt_nodes=("target_rebuilt_nodes","mean"),edge_density=("edge_density","mean")).reset_index()
 sm.to_csv(OUT/"density_matched_closure_vs_random_summary_2026-12-13.csv",index=False);print(sm.to_string(index=False))
if __name__=="__main__":main()
