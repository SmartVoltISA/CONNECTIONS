#!/usr/bin/env python3
"""Hysteresis test for reciprocal-memory agents. Python 3.10+."""
from collections import defaultdict
import csv, heapq, json, math, random, statistics
from pathlib import Path

N,BARRIER=11,5
START,GOAL=(5,0),(5,10)
OPENINGS=[1,3,5,7,9]
ALPHA,NOISE=0.6,0.18

def graph(openings):
    adj=defaultdict(list)
    for r in range(N):
        for c in range(N):
            for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
                rr,cc=r+dr,c+dc
                if not(0<=rr<N and 0<=cc<N):continue
                if (c==BARRIER and r not in openings) or (cc==BARRIER and rr not in openings):continue
                e=tuple(sorted(((r,c),(rr,cc))))
                adj[(r,c)].append(((rr,cc),e))
    return adj

def route(adj,mem,noise,rng):
    dist={START:0.0};prev={};q=[(0.0,START)]
    while q:
        d,u=heapq.heappop(q)
        if d!=dist[u]:continue
        if u==GOAL:break
        for v,e in adj[u]:
            cost=1+ALPHA*math.log1p(mem.get(e,0.0))
            if noise:cost+=rng.gammavariate(1.0,noise)
            nd=d+cost
            if nd<dist.get(v,float("inf")):
                dist[v]=nd;prev[v]=(u,e);heapq.heappush(q,(nd,v))
    if GOAL not in dist:raise RuntimeError("Goal unreachable")
    p=[];cur=GOAL
    while cur!=START:
        parent,e=prev[cur];p.append(e);cur=parent
    return list(reversed(p))

def cross_row(path):
    for a,b in path:
        if {a[1],b[1]}=={BARRIER-1,BARRIER}:return a[0]
    return None

def run(seed,decay,reset_on_reopen):
    rng=random.Random(seed)
    mem=[defaultdict(float),defaultdict(float)]
    def phase(adj,episodes,noise_fn):
        rows=[[],[]]
        for ep in range(episodes):
            for m in mem:
                for e in list(m):m[e]*=decay
            noise=noise_fn(ep)
            paths=[route(adj,dict(mem[i]),noise,rng) for i in (0,1)]
            for i in (0,1):rows[i].append(cross_row(paths[i]))
            for e in paths[1]:mem[0][e]+=1.0
            for e in paths[0]:mem[1][e]+=1.0
        return rows

    adj_open=graph(OPENINGS)
    phase(adj_open,80,lambda ep:NOISE)
    frozen=[route(adj_open,dict(mem[i]),0.0,rng) for i in (0,1)]
    original=(cross_row(frozen[0]),cross_row(frozen[1]))
    closed_row=original[0]
    adj_closed=graph([r for r in OPENINGS if r!=closed_row])

    phase(adj_closed,60,lambda ep:NOISE if ep<20 else 0.0)

    if reset_on_reopen:
        mem=[defaultdict(float),defaultdict(float)]
    reopened=phase(adj_open,60,lambda ep:NOISE if ep<20 else 0.0)
    final_pair=(reopened[0][-1],reopened[1][-1])
    tail_a,tail_b=reopened[0][-10:],reopened[1][-10:]
    stable=int(len(set(tail_a))==1 and len(set(tail_b))==1 and tail_a[0]!=tail_b[0])
    return {
        "seed":seed,"decay":decay,"reset_on_reopen":reset_on_reopen,
        "original_A_row":original[0],"original_B_row":original[1],
        "closed_row":closed_row,"final_A_row":final_pair[0],"final_B_row":final_pair[1],
        "original_pair_restored":int(final_pair==original),
        "stable_distinct_after_reopen":stable
    }

def main():
    rows=[]
    for decay in (0.85,0.94,0.99):
        for reset in (False,True):
            rows.extend(run(seed,decay,reset) for seed in range(100))
    agg=[]
    for decay in (0.85,0.94,0.99):
        carry=[r for r in rows if r["decay"]==decay and not r["reset_on_reopen"]]
        reset=[r for r in rows if r["decay"]==decay and r["reset_on_reopen"]]
        carry_rate=statistics.mean(r["original_pair_restored"] for r in carry)
        reset_rate=statistics.mean(r["original_pair_restored"] for r in reset)
        agg.append({
            "decay":decay,"n_per_condition":100,
            "carry_restore_fraction":carry_rate,
            "reset_restore_fraction":reset_rate,
            "paired_restore_gain":carry_rate-reset_rate,
            "carry_stable_distinct_fraction":statistics.mean(r["stable_distinct_after_reopen"] for r in carry),
            "reset_stable_distinct_fraction":statistics.mean(r["stable_distinct_after_reopen"] for r in reset)
        })
    with Path("hysteresis_per_seed.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    with Path("hysteresis_aggregate.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(agg[0]));w.writeheader();w.writerows(agg)
    Path("hysteresis_summary.json").write_text(json.dumps({"conditions":agg,"total_runs":len(rows)},indent=2),encoding="utf-8")
    print(json.dumps({"conditions":agg,"total_runs":len(rows)},indent=2))

if __name__=="__main__":
    main()
