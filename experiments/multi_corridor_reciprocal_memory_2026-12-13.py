#!/usr/bin/env python3
"""Multi-corridor reciprocal-memory experiment. Python 3.10+."""
from collections import defaultdict
import csv, heapq, json, math, random, statistics
from pathlib import Path

N, BARRIER = 11, 5
START, GOAL = (5,0), (5,10)
NOISE, EPISODES, POST = 0.18, 80, 40

def build_graph(openings):
    adj = defaultdict(list)
    for r in range(N):
        for c in range(N):
            for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
                rr,cc=r+dr,c+dc
                if not (0<=rr<N and 0<=cc<N):
                    continue
                if (c==BARRIER and r not in openings) or (cc==BARRIER and rr not in openings):
                    continue
                edge=tuple(sorted(((r,c),(rr,cc))))
                adj[(r,c)].append(((rr,cc),edge))
    return adj

def route(adj, memory, alpha, noise, rng):
    dist={START:0.0}; prev={}; queue=[(0.0,START)]
    while queue:
        d,u=heapq.heappop(queue)
        if d!=dist[u]: continue
        if u==GOAL: break
        for v,edge in adj[u]:
            cost=1.0+alpha*math.log1p(memory.get(edge,0.0))
            if noise:
                cost+=rng.gammavariate(1.0,noise)
            nd=d+cost
            if nd<dist.get(v,float("inf")):
                dist[v]=nd; prev[v]=(u,edge); heapq.heappush(queue,(nd,v))
    if GOAL not in dist: raise RuntimeError("Goal unreachable")
    path=[]; cur=GOAL
    while cur!=START:
        parent,edge=prev[cur]; path.append(edge); cur=parent
    return list(reversed(path))

def jaccard(a,b):
    a,b=set(a),set(b)
    return 1.0-len(a&b)/max(1,len(a|b))

def crossing_row(path):
    for a,b in path:
        if {a[1],b[1]}=={BARRIER-1,BARRIER}:
            return a[0]
    return None

def run(seed, openings, alpha, decay):
    adj=build_graph(openings); rng=random.Random(seed)
    memory=[defaultdict(float),defaultdict(float)]
    history=[[],[]]
    for _ in range(EPISODES):
        for m in memory:
            for e in list(m): m[e]*=decay
        paths=[route(adj,dict(memory[i]),alpha,NOISE,rng) for i in (0,1)]
        for i in (0,1): history[i].append(paths[i])
        for e in paths[1]: memory[0][e]+=1.0
        for e in paths[0]: memory[1][e]+=1.0

    frozen=[route(adj,dict(memory[i]),alpha,0.0,rng) for i in (0,1)]
    frozen_distance=jaccard(frozen[0],frozen[1])
    frozen_rows=(crossing_row(frozen[0]),crossing_row(frozen[1]))

    post=[[],[]]
    for _ in range(POST):
        for m in memory:
            for e in list(m): m[e]*=decay
        paths=[route(adj,dict(memory[i]),alpha,0.0,rng) for i in (0,1)]
        for i in (0,1): post[i].append(paths[i])
        for e in paths[1]: memory[0][e]+=1.0
        for e in paths[0]: memory[1][e]+=1.0

    post_dist=[jaccard(post[0][i],post[1][i]) for i in range(10,POST)]
    return {
        "seed":seed,"openings":";".join(map(str,openings)),
        "alpha":alpha,"decay":decay,
        "frozen_distance":frozen_distance,
        "post_final_distance":jaccard(post[0][-1],post[1][-1]),
        "post_mean_distance":statistics.mean(post_dist),
        "row_A":frozen_rows[0],"row_B":frozen_rows[1],
        "distinct_passages":int(frozen_rows[0]!=frozen_rows[1])
    }

def run_no_memory(seed, openings):
    adj=build_graph(openings); rng=random.Random(seed)
    noisy=[route(adj,{},0.0,NOISE,rng) for _ in (0,1)]
    deterministic=[route(adj,{},0.0,0.0,rng) for _ in (0,1)]
    return {"seed":seed,"openings":";".join(map(str,openings)),
            "noisy_distance":jaccard(noisy[0],noisy[1]),
            "post_noise_distance":jaccard(deterministic[0],deterministic[1]),
            "row_A":crossing_row(deterministic[0]),
            "row_B":crossing_row(deterministic[1])}

def main():
    configs=[]
    for alpha in (0.6,1.0,1.5,2.0,3.0,4.0):
        configs.append((f"3_corridors_alpha_{alpha}",[1,5,9],alpha,0.94))
    configs += [
        ("3_corridors_decay_085",[1,5,9],1.5,0.85),
        ("3_corridors_decay_099",[1,5,9],1.5,0.99),
        ("4_corridors",[1,3,7,9],0.6,0.94),
        ("5_corridors",[1,3,5,7,9],0.6,0.94)
    ]
    rows=[]
    for label,openings,alpha,decay in configs:
        for seed in range(100):
            row=run(seed,openings,alpha,decay); row["condition"]=label; rows.append(row)
    controls=[]
    for label,openings in (("3_corridors",[1,5,9]),("4_corridors",[1,3,7,9]),("5_corridors",[1,3,5,7,9])):
        for seed in range(100):
            row=run_no_memory(seed,openings); row["condition"]=label; controls.append(row)

    agg=[]
    for label,openings,alpha,decay in configs:
        group=[r for r in rows if r["condition"]==label]
        agg.append({
            "condition":label,"alpha":alpha,"decay":decay,"n":len(group),
            "distinct_passage_fraction":statistics.mean(r["distinct_passages"] for r in group),
            "frozen_distance_mean":statistics.mean(r["frozen_distance"] for r in group),
            "post_distance_mean":statistics.mean(r["post_final_distance"] for r in group),
            "post_persistence_mean":statistics.mean(r["post_mean_distance"] for r in group)
        })
    control_agg=[]
    for label in ("3_corridors","4_corridors","5_corridors"):
        group=[r for r in controls if r["condition"]==label]
        control_agg.append({"condition":label,"n":len(group),
            "post_noise_distance_mean":statistics.mean(r["post_noise_distance"] for r in group),
            "same_passage_fraction":statistics.mean(r["row_A"]==r["row_B"] for r in group)})

    out=Path(".")
    for filename,data in (("multi_corridor_per_seed.csv",rows),
                          ("multi_corridor_no_memory_controls.csv",controls)):
        with (out/filename).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    with (out/"multi_corridor_aggregate.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(agg[0]));w.writeheader();w.writerows(agg)
    (out/"multi_corridor_summary.json").write_text(
        json.dumps({"conditions":agg,"no_memory_controls":control_agg,
                    "runs":len(rows)+len(controls)},indent=2),encoding="utf-8")
    print(json.dumps({"conditions":agg,"no_memory_controls":control_agg},indent=2))

if __name__=="__main__":
    main()
