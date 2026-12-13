#!/usr/bin/env python3
"""Dynamic corridor closure with reciprocal memory. Python 3.10+."""
from collections import defaultdict
import csv, heapq, json, math, random, statistics
from pathlib import Path

N, BARRIER = 11, 5
START, GOAL = (5,0), (5,10)
INITIAL_OPENINGS = [1,3,5,7,9]
NOISE, PRE_EPISODES, POST_EPISODES = 0.18, 80, 60
ALPHA = 0.6

def build_graph(openings):
    adj=defaultdict(list)
    for r in range(N):
        for c in range(N):
            for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
                rr,cc=r+dr,c+dc
                if not (0<=rr<N and 0<=cc<N): continue
                if (c==BARRIER and r not in openings) or (cc==BARRIER and rr not in openings):
                    continue
                edge=tuple(sorted(((r,c),(rr,cc))))
                adj[(r,c)].append(((rr,cc),edge))
    return adj

def route(adj,memory,noise,rng):
    dist={START:0.0};prev={};queue=[(0.0,START)]
    while queue:
        d,u=heapq.heappop(queue)
        if d!=dist[u]:continue
        if u==GOAL:break
        for v,edge in adj[u]:
            cost=1.0+ALPHA*math.log1p(memory.get(edge,0.0))
            if noise:cost+=rng.gammavariate(1.0,noise)
            nd=d+cost
            if nd<dist.get(v,float("inf")):
                dist[v]=nd;prev[v]=(u,edge);heapq.heappush(queue,(nd,v))
    if GOAL not in dist:raise RuntimeError("Goal unreachable")
    path=[];cur=GOAL
    while cur!=START:
        parent,edge=prev[cur];path.append(edge);cur=parent
    return list(reversed(path))

def crossing_row(path):
    for a,b in path:
        if {a[1],b[1]}=={BARRIER-1,BARRIER}:return a[0]
    return None

def jaccard(a,b):
    a,b=set(a),set(b)
    return 1.0-len(a&b)/max(1,len(a|b))

def run(seed,decay,reset_memory=False,disable_after_change=False):
    rng=random.Random(seed)
    memory=[defaultdict(float),defaultdict(float)]
    adj=build_graph(INITIAL_OPENINGS)

    for _ in range(PRE_EPISODES):
        for m in memory:
            for e in list(m):m[e]*=decay
        paths=[route(adj,dict(memory[i]),NOISE,rng) for i in (0,1)]
        for e in paths[1]:memory[0][e]+=1.0
        for e in paths[0]:memory[1][e]+=1.0

    frozen=[route(adj,dict(memory[i]),0.0,rng) for i in (0,1)]
    closed_row=crossing_row(frozen[0])
    openings=[r for r in INITIAL_OPENINGS if r!=closed_row]
    changed_adj=build_graph(openings)

    if reset_memory:
        memory=[defaultdict(float),defaultdict(float)]

    rows=[[],[]]; distances=[]
    for ep in range(POST_EPISODES):
        if disable_after_change:
            snapshots=[{},{}]
            noise=0.0
        else:
            for m in memory:
                for e in list(m):m[e]*=decay
            snapshots=[dict(memory[0]),dict(memory[1])]
            noise=NOISE if ep<20 else 0.0

        paths=[route(changed_adj,snapshots[i],noise,rng) for i in (0,1)]
        for i in (0,1):rows[i].append(crossing_row(paths[i]))
        distances.append(jaccard(paths[0],paths[1]))

        if not disable_after_change:
            for e in paths[1]:memory[0][e]+=1.0
            for e in paths[0]:memory[1][e]+=1.0

    tail_a,tail_b=rows[0][-10:],rows[1][-10:]
    stable_tail=int(len(set(tail_a))==1 and len(set(tail_b))==1 and tail_a[0]!=tail_b[0])
    first_stable=None
    for i in range(51):
        a,b=rows[0][i:i+10],rows[1][i:i+10]
        if len(set(a))==1 and len(set(b))==1 and a[0]!=b[0]:
            first_stable=i+1;break
    return {
        "seed":seed,"decay":decay,"reset_memory":reset_memory,
        "disable_after_change":disable_after_change,"closed_row":closed_row,
        "stable_distinct_tail":stable_tail,
        "distinct_passages_final":int(rows[0][-1]!=rows[1][-1]),
        "first_stable_episode":first_stable,
        "post_divergence_last20":statistics.mean(distances[-20:])
    }

def main():
    rows=[]
    for decay in (0.85,0.94,0.99):
        rows.extend(run(seed,decay) for seed in range(100))
    rows.extend(run(seed,0.94,reset_memory=True) for seed in range(100))
    rows.extend(run(seed,0.94,disable_after_change=True) for seed in range(100))

    conditions=[]
    labels=[("carry_085",lambda r:r["decay"]==0.85 and not r["reset_memory"] and not r["disable_after_change"]),
            ("carry_094",lambda r:r["decay"]==0.94 and not r["reset_memory"] and not r["disable_after_change"]),
            ("carry_099",lambda r:r["decay"]==0.99 and not r["reset_memory"] and not r["disable_after_change"]),
            ("reset_memory",lambda r:r["reset_memory"]),
            ("disable_memory",lambda r:r["disable_after_change"])]
    for label,pred in labels:
        group=[r for r in rows if pred(r)]
        times=[r["first_stable_episode"] if r["first_stable_episode"] is not None else 61 for r in group]
        conditions.append({
            "condition":label,"n":len(group),
            "stable_distinct_tail_fraction":statistics.mean(r["stable_distinct_tail"] for r in group),
            "distinct_passages_final_fraction":statistics.mean(r["distinct_passages_final"] for r in group),
            "mean_first_stable_episode":None if label=="disable_memory" else statistics.mean(times),
            "post_divergence_last20_mean":statistics.mean(r["post_divergence_last20"] for r in group)
        })

    with Path("dynamic_capacity_per_seed.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    with Path("dynamic_capacity_aggregate.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(conditions[0]));w.writeheader();w.writerows(conditions)
    Path("dynamic_capacity_summary.json").write_text(
        json.dumps({"conditions":conditions,"total_runs":len(rows)},indent=2),encoding="utf-8")
    print(json.dumps({"conditions":conditions,"total_runs":len(rows)},indent=2))

if __name__=="__main__":
    main()
