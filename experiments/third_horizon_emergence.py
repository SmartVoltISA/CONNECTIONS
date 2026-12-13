#!/usr/bin/env python3
"""Reproducible toy experiment: emergence of joint reachability from two partial graphs.

This is a graph-theoretic demonstration only. It does not model cognition, emotion,
physical fields, consciousness, or thermodynamics.
"""
from __future__ import annotations
import csv
import json
import random
import statistics
from pathlib import Path

SEED = 20261213
N_NODES = 36
N_REPEATS = 500
P_EXTRA_EDGE = 0.03
P_OBSERVE_EDGE = 0.35
EDGE_LOSS = 0.20


def reachable_pairs(n: int, edges: set[tuple[int, int]]) -> set[tuple[int, int]]:
    adjacency = [set() for _ in range(n)]
    for u, v in edges:
        adjacency[u].add(v)
        adjacency[v].add(u)
    result = set()
    for source in range(n):
        visited = {source}
        stack = [source]
        while stack:
            node = stack.pop()
            for neighbor in adjacency[node]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)
        result.update((source, target) for target in visited if target > source)
    return result


def make_latent_graph(rng: random.Random) -> set[tuple[int, int]]:
    # Connected base (random spanning tree), plus sparse additional relations.
    order = list(range(N_NODES))
    rng.shuffle(order)
    edges: set[tuple[int, int]] = set()
    for i in range(1, N_NODES):
        u, v = order[i], order[rng.randrange(i)]
        edges.add((min(u, v), max(u, v)))
    for u in range(N_NODES):
        for v in range(u + 1, N_NODES):
            if (u, v) not in edges and rng.random() < P_EXTRA_EDGE:
                edges.add((u, v))
    return edges


def run_trial(rng: random.Random, trial: int) -> dict:
    latent = make_latent_graph(rng)
    graph_a = {edge for edge in latent if rng.random() < P_OBSERVE_EDGE}
    graph_b = {edge for edge in latent if rng.random() < P_OBSERVE_EDGE}
    combined = graph_a | graph_b

    reach_a = reachable_pairs(N_NODES, graph_a)
    reach_b = reachable_pairs(N_NODES, graph_b)
    reach_combined = reachable_pairs(N_NODES, combined)

    # A pair is "new jointly reachable" if it is connected in the combined
    # graph but was not connected in either agent's graph alone.
    new_joint = reach_combined - (reach_a | reach_b)

    # Robustness probe: randomly remove a fraction of combined edges.
    surviving = {edge for edge in combined if rng.random() >= EDGE_LOSS}
    reach_after_loss = reachable_pairs(N_NODES, surviving)
    retained_new = len(new_joint & reach_after_loss)

    # Structural null: without shared node identity (separate namespaces),
    # A and B have no cross-layer bridges; cross-layer reachability is zero.
    # This is a deliberately simple alignment control, not a cognition control.
    null_cross_layer_pairs = 0

    return {
        "trial": trial,
        "latent_edges": len(latent),
        "A_edges": len(graph_a),
        "B_edges": len(graph_b),
        "combined_edges": len(combined),
        "reachable_pairs_A": len(reach_a),
        "reachable_pairs_B": len(reach_b),
        "reachable_pairs_combined": len(reach_combined),
        "new_joint_reachable_pairs": len(new_joint),
        "retained_new_pairs_after_edge_loss": retained_new,
        "null_unaligned_cross_layer_pairs": null_cross_layer_pairs,
    }


def summarize(rows: list[dict]) -> dict:
    summary = {
        "metadata": {
            "seed": SEED,
            "repeats": N_REPEATS,
            "nodes_per_agent": N_NODES,
            "latent_graph": "random spanning tree plus independent extra edges",
            "extra_edge_probability": P_EXTRA_EDGE,
            "per_agent_edge_observation_probability": P_OBSERVE_EDGE,
            "edge_loss_fraction": EDGE_LOSS,
            "metric_definition": (
                "new_joint_reachable_pairs = pairs connected in A union B "
                "but not connected in A alone or B alone"
            ),
            "scope": "toy graph topology; not a model of minds or physical reality",
        },
        "metrics": {},
    }
    metric_names = [k for k in rows[0] if k != "trial"]
    for name in metric_names:
        values = [row[name] for row in rows]
        summary["metrics"][name] = {
            "mean": statistics.mean(values),
            "population_sd": statistics.pstdev(values),
            "min": min(values),
            "max": max(values),
        }
    total_new = sum(row["new_joint_reachable_pairs"] for row in rows)
    total_retained = sum(row["retained_new_pairs_after_edge_loss"] for row in rows)
    summary["aggregate"] = {
        "trials_with_at_least_one_new_joint_pair": sum(
            row["new_joint_reachable_pairs"] > 0 for row in rows
        ),
        "total_new_joint_pairs_across_trials": total_new,
        "total_retained_after_edge_loss": total_retained,
        "aggregate_retention_fraction": total_retained / total_new if total_new else None,
    }
    return summary


def main() -> None:
    rng = random.Random(SEED)
    rows = [run_trial(rng, i + 1) for i in range(N_REPEATS)]
    summary = summarize(rows)
    out = Path(__file__).resolve().parent
    with (out / "third_horizon_emergence_2026-12-13.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (out / "third_horizon_emergence_2026-12-13-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
