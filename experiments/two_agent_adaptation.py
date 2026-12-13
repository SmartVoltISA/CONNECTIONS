#!/usr/bin/env python3
"""Two-agent adaptive route experiment (fixed graph, shared/private memory)."""
from __future__ import annotations
import argparse, csv, heapq, json, math, statistics, random
from collections import defaultdict
from pathlib import Path

N=9
START=(4,0)
GOAL=(4,8)
EPISODES=60
SEEDS=100
DECAY=0.94
REINFORCEMENT=0.35
PRIVATE_PENALTY=0.18
SHARED_ATTRACTION=0.65
SHARED_AVOIDANCE=1.00

def edge(a,b):
    return tuple(sorted((a[0]*N+a[1],b[0]*N+b[1])))

def neighbors(p):
    r,c=p
    for q in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
        if not (0<=q[0]<N and 0<=q[1]<N): continue
        # Vertical barrier between columns 3/4 and 4/5; only rows 1 and 7 are crossings.
        crosses_wall = (c, q[1]) in ((3,4),(4,3),(4,5),(5,4))
        if crosses_wall and r not in (1,7): continue
        yield q

def shortest_path(agent, shared, private, coupled, memory):
    pq=[(0.0,START,(START,))]
    best={START:0.0}
    while pq:
        cost,u,path=heapq.heappop(pq)
        if u==GOAL: return list(path)
        if cost>best.get(u,float("inf")): continue
        for v in neighbors(u):
            e=edge(u,v)
            own=private[agent][e] if memory else 0.0
            cross=shared[e] if coupled else 0.0
            step=1.0 + PRIVATE_PENALTY*own
            if agent=="A": step -= SHARED_ATTRACTION*cross
            else: step += SHARED_AVOIDANCE*cross
            step=max(0.10,step)
            nc=cost+step
            if nc<best.get(v,float("inf")):
                best[v]=nc
                heapq.heappush(pq,(nc,v,path+(v,)))
    raise RuntimeError("No route")

def run(seed,mode,episodes):
    rng=random.Random(seed)
    shared=defaultdict(float)
    private={"A":defaultdict(float),"B":defaultdict(float)}
    coupled=mode=="coupled"
    memory=mode!="no_memory"
    agents=("A","B") if mode not in ("solo_A","solo_B") else (mode[-1],)
    history={"A":[],"B":[]}
    for _ in range(episodes):
        for e in list(shared): shared[e]*=DECAY
        for a in private:
            for e in list(private[a]): private[a][e]*=DECAY
        order=list(agents); rng.shuffle(order)
        for a in order:
            p=shortest_path(a,shared,private,coupled,memory)
            history[a].append(p)
            for x,y in zip(p,p[1:]):
                e=edge(x,y)
                if memory: private[a][e]+=1.0
                if coupled: shared[e]+=REINFORCEMENT
    if len(agents)==2:
        lastA={edge(x,y) for x,y in zip(history["A"][-1],history["A"][-1][1:])}
        lastB={edge(x,y) for x,y in zip(history["B"][-1],history["B"][-1][1:])}
        overlap=len(lastA&lastB)/len(lastA|lastB)
        distinct=len(lastA^lastB)
        switching_B=sum(history["B"][i]!=history["B"][i-1] for i in range(1,episodes))
        lengthsA=[len(p)-1 for p in history["A"]]
        lengthsB=[len(p)-1 for p in history["B"]]
        all_edges=set().union(*[{edge(x,y) for x,y in zip(p,p[1:])} for a in agents for p in history[a]])
    else:
        overlap=math.nan; distinct=math.nan; switching_B=math.nan
        lengthsA=[len(p)-1 for p in history["A"]] if "A" in agents else []
        lengthsB=[len(p)-1 for p in history["B"]] if "B" in agents else []
        all_edges=set().union(*[{edge(x,y) for x,y in zip(p,p[1:])} for a in agents for p in history[a]])
    return {
        "seed":seed,"mode":mode,
        "mean_length_A":statistics.mean(lengthsA) if lengthsA else None,
        "mean_length_B":statistics.mean(lengthsB) if lengthsB else None,
        "unique_edges":len(all_edges),
        "final_route_overlap":overlap,
        "final_route_edge_difference":distinct,
        "B_route_switches":switching_B,
        "shared_memory_mass":sum(shared.values())
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--seeds",type=int,default=SEEDS)
    ap.add_argument("--episodes",type=int,default=EPISODES)
    ap.add_argument("--out",default=".")
    args=ap.parse_args()
    rows=[]
    for mode in ("coupled","uncoupled","no_memory","solo_A","solo_B"):
        for seed in range(args.seeds):
            rows.append(run(seed,mode,args.episodes))
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    with (out/"two_agent_adaptation_2026-12-13.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    summary={}
    for mode in ("coupled","uncoupled","no_memory","solo_A","solo_B"):
        rr=[r for r in rows if r["mode"]==mode]
        def avg(k):
            vals=[r[k] for r in rr if r[k] is not None and not (isinstance(r[k],float) and math.isnan(r[k]))]
            return statistics.mean(vals) if vals else None
        summary[mode]={"n":len(rr),"mean_length_A":avg("mean_length_A"),"mean_length_B":avg("mean_length_B"),
                       "mean_unique_edges":avg("unique_edges"),"mean_final_route_overlap":avg("final_route_overlap"),
                       "mean_final_route_edge_difference":avg("final_route_edge_difference"),
                       "mean_B_route_switches":avg("B_route_switches"),"mean_shared_memory_mass":avg("shared_memory_mass")}
    c={r["seed"]:r for r in rows if r["mode"]=="coupled"}
    u={r["seed"]:r for r in rows if r["mode"]=="uncoupled"}
    summary["paired_coupled_minus_uncoupled"]={
        k:statistics.mean(c[s][k]-u[s][k] for s in c)
        for k in ("mean_length_A","mean_length_B","unique_edges","final_route_overlap","final_route_edge_difference","B_route_switches")
    }
    summary["design"]={
        "graph":"9x9 four-neighbor grid; vertical wall between columns 3/4 and 4/5 with crossings at rows 1 and 7",
        "agents":{"A":"exploiter: seeks edges reinforced by shared history","B":"explorer: avoids edges reinforced by shared history"},
        "memory":"private edge-use traces for each agent; shared trace when coupling is enabled; exponential decay 0.94 per episode",
        "episodes_per_seed":args.episodes,"seeds":args.seeds,
        "controls":["uncoupled: private memory only, no shared cross-agent trace","no_memory: neither private nor shared memory","solo_A and solo_B: single-agent baselines"],
        "limitations":["The graph is fixed; no new edges are created.","The agents are deterministic shortest-path policies with designed cost functions.","This tests a computational mechanism, not physical light/matter or cognition."]
    }
    (out/"two_agent_adaptation_2026-12-13-summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
