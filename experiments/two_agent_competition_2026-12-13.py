#!/usr/bin/env python3
"""Two-agent reciprocal-memory competition experiment.
Python 3.10+. Writes per-seed CSV, aggregate CSV, sweep CSV, and JSON summary.
"""
from collections import defaultdict
import csv, heapq, json, math, random, statistics
from pathlib import Path

N = 9
START, GOAL = (4, 0), (4, 8)
NOISE, EPISODES, POST, SEEDS = 0.18, 80, 40, 200
ALPHA, DECAY = 0.60, 0.94

ADJ = defaultdict(list)
for r in range(N):
    for c in range(N):
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            rr, cc = r + dr, c + dc
            if not (0 <= rr < N and 0 <= cc < N):
                continue
            if (c == 4 and r not in (1,7)) or (cc == 4 and rr not in (1,7)):
                continue
            edge = tuple(sorted(((r,c),(rr,cc))))
            ADJ[(r,c)].append(((rr,cc), edge))

def route(memory, mode, alpha, noise, rng):
    dist, prev = {START: 0.0}, {}
    queue = [(0.0, START)]
    while queue:
        d, u = heapq.heappop(queue)
        if d != dist[u]:
            continue
        if u == GOAL:
            break
        for v, edge in ADJ[u]:
            m = memory.get(edge, 0.0)
            if mode == "positive":
                cost = max(0.05, 1.0 - alpha * math.log1p(m))
            elif mode in ("avoid", "none"):
                cost = 1.0 + (alpha * math.log1p(m) if mode == "avoid" else 0.0)
            else:
                raise ValueError(mode)
            if noise:
                cost += rng.gammavariate(1.0, noise)
            nd = d + cost
            if nd < dist.get(v, float("inf")):
                dist[v], prev[v] = nd, (u, edge)
                heapq.heappush(queue, (nd, v))
    if GOAL not in dist:
        raise RuntimeError("Goal unreachable")
    path, cur = [], GOAL
    while cur != START:
        parent, edge = prev[cur]
        path.append(edge)
        cur = parent
    return list(reversed(path))

def jaccard_distance(a, b):
    a, b = set(a), set(b)
    return 1.0 - len(a & b) / max(1, len(a | b))

def choose_memory(mode, memories, agent):
    if mode == "none":
        return {}
    if mode in ("self", "competition"):
        return dict(memories[agent])
    if mode == "shared_positive":
        return dict(memories[0])
    raise ValueError(mode)

def update_memories(mode, memories, paths):
    if mode == "self":
        for i in (0,1):
            for edge in paths[i]:
                memories[i][edge] += 1.0
    elif mode == "competition":
        for edge in paths[1]:
            memories[0][edge] += 1.0
        for edge in paths[0]:
            memories[1][edge] += 1.0
    elif mode == "shared_positive":
        for path in paths:
            for edge in path:
                memories[0][edge] += 1.0

def decay_memories(memories, decay):
    for memory in memories:
        for edge in list(memory):
            memory[edge] *= decay

def run(seed, mode, alpha=ALPHA, decay=DECAY, episodes=EPISODES, post=POST):
    rng = random.Random(seed)
    memories = [defaultdict(float), defaultdict(float)]
    history = [[], []]
    for _ in range(episodes):
        decay_memories(memories, decay)
        snapshots = [choose_memory(mode, memories, i) for i in (0,1)]
        route_mode = "positive" if mode == "shared_positive" else ("avoid" if mode in ("self","competition") else "none")
        paths = [route(snapshots[i], route_mode, alpha, NOISE, rng) for i in (0,1)]
        for i in (0,1):
            history[i].append(paths[i])
        update_memories(mode, memories, paths)

    pre_distance = jaccard_distance(history[0][-1], history[1][-1])
    frozen = [route(choose_memory(mode, memories, i),
                    "positive" if mode == "shared_positive" else ("avoid" if mode in ("self","competition") else "none"),
                    alpha, 0.0, rng) for i in (0,1)]
    frozen_distance = jaccard_distance(frozen[0], frozen[1])

    post_history = [[], []]
    for _ in range(post):
        decay_memories(memories, decay)
        snapshots = [choose_memory(mode, memories, i) for i in (0,1)]
        route_mode = "positive" if mode == "shared_positive" else ("avoid" if mode in ("self","competition") else "none")
        paths = [route(snapshots[i], route_mode, alpha, 0.0, rng) for i in (0,1)]
        for i in (0,1):
            post_history[i].append(paths[i])
        update_memories(mode, memories, paths)

    distances = [jaccard_distance(post_history[0][i], post_history[1][i])
                 for i in range(10, post)]
    unique = set(edge for agent in post_history for path in agent[-20:] for edge in path)
    return {
        "seed": seed, "mode": mode, "alpha": alpha, "decay": decay,
        "pre_noise_final_distance": pre_distance,
        "frozen_memory_zero_noise_distance": frozen_distance,
        "post_noise_final_distance": jaccard_distance(post_history[0][-1], post_history[1][-1]),
        "post_noise_mean_distance_episodes_11_40": statistics.mean(distances),
        "unique_edges_last20_post": len(unique),
        "post_mean_route_len_A": statistics.mean(map(len, post_history[0])),
        "post_mean_route_len_B": statistics.mean(map(len, post_history[1]))
    }

def mean_ci(values):
    mean = statistics.mean(values)
    sd = statistics.stdev(values) if len(values) > 1 else 0.0
    se = sd / math.sqrt(len(values))
    return mean, mean - 1.96*se, mean + 1.96*se

def main():
    modes = ["none", "self", "competition", "shared_positive"]
    rows = [run(seed, mode) for mode in modes for seed in range(SEEDS)]
    agg = []
    for mode in modes:
        group = [r for r in rows if r["mode"] == mode]
        record = {"mode": mode, "n": len(group)}
        for key in ("pre_noise_final_distance", "frozen_memory_zero_noise_distance",
                    "post_noise_final_distance", "post_noise_mean_distance_episodes_11_40",
                    "unique_edges_last20_post"):
            m, lo, hi = mean_ci([r[key] for r in group])
            record[key+"_mean"] = m
            record[key+"_ci95_low"] = lo
            record[key+"_ci95_high"] = hi
        agg.append(record)

    sweep = []
    for alpha in (0.1, 0.3, 0.6, 1.0):
        for decay in (0.85, 0.94, 0.99):
            group = [run(seed, "competition", alpha, decay) for seed in range(100)]
            sweep.append({
                "mode":"competition", "alpha":alpha, "decay":decay, "n":len(group),
                "pre_distance_mean":statistics.mean(r["pre_noise_final_distance"] for r in group),
                "post_distance_mean":statistics.mean(r["post_noise_final_distance"] for r in group),
                "post_persistence_mean":statistics.mean(r["post_noise_mean_distance_episodes_11_40"] for r in group),
                "fraction_post_distance_gt_0_5":statistics.mean(r["post_noise_final_distance"] > 0.5 for r in group)
            })

    out = Path(".")
    with (out/"two_agent_competition_per_seed.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    with (out/"two_agent_competition_aggregate.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(agg[0]))
        w.writeheader(); w.writerows(agg)
    with (out/"two_agent_competition_sweep.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sweep[0]))
        w.writeheader(); w.writerows(sweep)
    (out/"two_agent_competition_summary.json").write_text(
        json.dumps({"experiment":"two-agent-reciprocal-memory-competition",
                    "seeds_per_main_mode":SEEDS, "episodes":EPISODES, "post_noise_episodes":POST,
                    "noise_scale":NOISE, "alpha":ALPHA, "decay":DECAY,
                    "aggregate":agg, "parameter_sweep":sweep}, indent=2),
        encoding="utf-8")
    print(json.dumps({"aggregate":agg, "parameter_sweep":sweep}, indent=2))

if __name__ == "__main__":
    main()
