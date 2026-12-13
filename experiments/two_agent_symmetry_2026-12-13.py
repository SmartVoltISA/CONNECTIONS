#!/usr/bin/env python3
"""Reproducible two-agent symmetry/shared-memory experiment.
Python 3.10+. Writes per-seed, aggregate CSV and JSON summary.
"""
from collections import defaultdict
import csv, heapq, json, math, random, statistics
from pathlib import Path

N = 9
START, GOAL = (4, 0), (4, 8)
NOISE, DECAY, EPISODES, SEEDS = 0.18, 0.94, 80, 200
CONDITIONS = [("no_memory", 0.0), ("shared_trail", 0.10),
              ("shared_trail", 0.35), ("shared_trail", 0.65)]

ADJ = defaultdict(list)
for r in range(N):
    for c in range(N):
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            rr, cc = r + dr, c + dc
            if not (0 <= rr < N and 0 <= cc < N):
                continue
            # Barrier at column 4; only rows 1 and 7 are passages.
            if cc == 4 and rr not in (1, 7):
                continue
            if c == 4 and r not in (1, 7):
                continue
            edge = tuple(sorted(((r,c),(rr,cc))))
            ADJ[(r,c)].append(((rr,cc), edge))

def route(memory, alpha, noise, rng):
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
            cost = max(0.05, 1.0 - alpha * math.log1p(m))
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

def distance(a, b):
    a, b = set(a), set(b)
    return 1.0 - len(a & b) / max(1, len(a | b))

def run(seed, condition, alpha):
    rng, memory = random.Random(seed), defaultdict(float)
    shared = condition != "no_memory"
    effective_alpha = alpha if shared else 0.0
    history = [[], []]
    for _ in range(EPISODES):
        if shared:
            for edge in list(memory):
                memory[edge] *= DECAY
        # Both agents see the same pre-episode snapshot.
        snapshot = dict(memory) if shared else {}
        paths = [route(snapshot, effective_alpha, NOISE, rng) for _ in (0,1)]
        for i, path in enumerate(paths):
            history[i].append(path)
        # Simultaneous update: no fixed first-mover advantage.
        if shared:
            for path in paths:
                for edge in path:
                    memory[edge] += 1.0

    final_distance = distance(history[0][-1], history[1][-1])
    variability = []
    for h in history:
        ds = [distance(h[i], h[j])
              for i in range(EPISODES-20, EPISODES)
              for j in range(i+1, EPISODES)]
        variability.append(statistics.mean(ds))

    # Intervention: freeze memory and remove stochastic noise.
    post = [route(dict(memory) if shared else {}, effective_alpha, 0.0, rng)
            for _ in (0,1)]
    unique = set()
    for h in history:
        for path in h[-20:]:
            unique.update(path)
    return {
        "seed": seed, "condition": condition, "alpha": effective_alpha,
        "final_cross_agent_distance": final_distance,
        "within_agent_variability": statistics.mean(variability),
        "post_noise_distance": distance(post[0], post[1]),
        "unique_edges_last20": len(unique),
        "final_len_A": len(history[0][-1]),
        "final_len_B": len(history[1][-1]),
        "memory_mass": sum(memory.values())
    }

def main():
    rows = [run(seed, name, alpha)
            for name, alpha in CONDITIONS for seed in range(SEEDS)]
    groups = {}
    for row in rows:
        key = (row["condition"], row["alpha"])
        groups.setdefault(key, []).append(row)
    aggregate = []
    for (name, alpha), group in groups.items():
        vals = [x["final_cross_agent_distance"] for x in group]
        mean = statistics.mean(vals)
        sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
        se = sd / math.sqrt(len(vals))
        aggregate.append({
            "condition": name, "alpha": alpha, "n": len(group),
            "final_cross_agent_distance_mean": mean,
            "ci95_low": mean - 1.96*se, "ci95_high": mean + 1.96*se,
            "within_agent_variability_mean": statistics.mean(
                x["within_agent_variability"] for x in group),
            "unique_edges_last20_mean": statistics.mean(
                x["unique_edges_last20"] for x in group),
            "post_noise_nonzero": sum(x["post_noise_distance"] > 0.01
                                      for x in group)
        })
    out = Path(".")
    with (out/"two_agent_symmetry_per_seed.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    with (out/"two_agent_symmetry_aggregate.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(aggregate[0]))
        w.writeheader(); w.writerows(aggregate)
    (out/"two_agent_symmetry_summary.json").write_text(
        json.dumps({"experiment":"two-agent-symmetry-shared-memory",
                    "seeds":SEEDS, "episodes":EPISODES, "noise":NOISE,
                    "decay":DECAY, "results":aggregate}, indent=2),
        encoding="utf-8")
    print(json.dumps(aggregate, indent=2))

if __name__ == "__main__":
    main()
