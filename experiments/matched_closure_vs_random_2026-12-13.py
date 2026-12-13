#!/usr/bin/env python3
"""Matched-budget test: triadic closure versus random link reinforcement."""
import numpy as np, pandas as pd
from pathlib import Path
from collections import defaultdict
OUT=Path(__file__).resolve().parent
N=60; UPDATES=1800; SEEDS=40

def clique_units(W,thr=.5):
 A=W>=thr; tris=[]
 for i in range(len(W)):
  js=np.where(A[i,i+1:])[0]+i+1
  for q,j in enumerate(js):
   for k in js[q+1:]:
    if A[j,k]: tris.append((i,j,k))
 if not tris:return []
 p=list(range(len(tris)))
 def find(x):
  while p[x]!=x:p[x]=p[p[x]];x=p[x]
  return x
 owners={}
 for q,tr in enumerate(tris):
  for e in ((tr[0],tr[1]),(tr[0],tr[2]),(tr[1],tr[2])):
   if e in owners:p[find(q)]=find(owners[e])
   else:owners[e]=q
 groups=defaultdict(set)
 for q,tr in enumerate(tris):groups[find(q)].update(tr)
 return [set(g) for g in groups.values() if len(g)>=3]

def initial_graph(seed):
 rng=np.random.default_rng(seed);W=np.zeros((N,N));groups=[set(range(m*5,(m+1)*5)) for m in range(6)]
 for g in groups:
  for i in g:
   for j in g:
    if i<j:W[i,j]=W[j,i]=.72
 for a in range(5):
  i=min(groups[a]);j=min(groups[a+1]);W[i,j]=W[j,i]=.32
 for i in range(N):
  for j in range(i+1,N):
   if W[i,j]==0 and rng.random()<.025:W[i,j]=W[j,i]=.24
 target=set(groups[0])
 for i in target:
  for j in target:
   if i<j:W[i,j]=W[j,i]=0
 return W,target

def choose_closure(W,rng):
 n=len(W)
 for _ in range(30):
  i=int(rng.integers(n));neigh=np.where((W[i]>=.20)&(np.arange(n)!=i))[0]
  if len(neigh):
   k=int(rng.choice(neigh));cand=np.where((W[k]>=.20)&(np.arange(n)!=i)&(W[i]<.5))[0]
   if len(cand):
    j=int(rng.choice(cand))
    if i!=j:return min(i,j),max(i,j)
 e=np.argwhere(np.triu(W,1)<.5);return tuple(map(int,e[int(rng.integers(len(e)))]))

def choose_random(W,rng):
 e=np.argwhere(np.triu(W,1)<.5);return tuple(map(int,e[int(rng.integers(len(e)))]))

def metrics(W,old,target):
 units=clique_units(W);tissue=sum(1 for a in range(len(units)) for b in range(a+1,len(units)) if any(W[i,j]>=.2 for i in units[a] for j in units[b]))
 covered=set().union(*units) if units else set();best=[max((len(o&g)/len(o|g) for o in old),default=0) for g in units];tj=[len(target&g)/len(target|g) for g in units];strong=int(np.count_nonzero(np.triu(W,1)>=.5))
 return dict(nodes=len(units),coverage=len(covered)/len(W),tissue_edges=tissue,strong_links=strong,largest_node_fraction=max((len(g)/len(W) for g in units),default=0),mean_node_size=float(np.mean([len(g) for g in units])) if units else 0,new_location_nodes=sum(x<.25 for x in best),old_like_nodes=sum(x>=.5 for x in best),target_rebuilt_nodes=sum(x>=.5 for x in tj),edge_density=2*strong/(len(W)*(len(W)-1)))

def run(seed,mode):
 W,target=initial_graph(seed);old=clique_units(W);rng=np.random.default_rng(seed+(1000 if mode=="closure" else 2000));rows=[]
 for step in range(1,UPDATES+1):
  W*=.99995;i,j=choose_closure(W,rng) if mode=="closure" else choose_random(W,rng);W[i,j]=min(1.5,W[i,j]+.22);W[j,i]=W[i,j]
  if step%50==0:
   r=metrics(W,old,target);r["step"]=step;rows.append(r)
 return pd.DataFrame(rows)

def main():
 frames=[]
 for mode in ["closure","random"]:
  for seed in range(SEEDS):
   h=run(seed,mode);h["mode"]=mode;h["seed"]=seed;frames.append(h)
 data=pd.concat(frames,ignore_index=True);data.to_csv(OUT/"matched_closure_vs_random_timeseries_2026-12-13.csv",index=False)
 s=data[data.step==UPDATES].groupby("mode").agg(nodes=("nodes","mean"),coverage=("coverage","mean"),tissue_edges=("tissue_edges","mean"),strong_links=("strong_links","mean"),largest_node_fraction=("largest_node_fraction","mean"),mean_node_size=("mean_node_size","mean"),edge_density=("edge_density","mean"),new_location_nodes=("new_location_nodes","mean"),old_like_nodes=("old_like_nodes","mean"),target_rebuilt_nodes=("target_rebuilt_nodes","mean")).reset_index()
 s.to_csv(OUT/"matched_closure_vs_random_summary_2026-12-13.csv",index=False);print(s.to_string(index=False))
if __name__=="__main__":main()
