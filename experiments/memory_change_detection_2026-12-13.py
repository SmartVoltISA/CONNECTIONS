#!/usr/bin/env python3
"""Context-aware memory change detector toy benchmark; synthetic only."""
from collections import defaultdict, deque
import csv, json, random, statistics

SEEDS, STEPS, SHIFT_AT, RETURN_AT = 500, 180, 80, 130
NOISE, WINDOW, THRESHOLD = 0.05, 8, 7

def simulate(case, seed):
    rng = random.Random(seed)
    active = {"A": 0, "B": 1}
    evidence = {"A": deque(maxlen=WINDOW), "B": deque(maxlen=WINDOW)}
    archive = defaultdict(list)
    events, correct = [], defaultdict(list)
    first, returned = None, None

    for t in range(STEPS):
        if case == "stable":
            truth, ctx = {"A": 0}, "A"
        elif case == "transient":
            truth, ctx = {"A": 0}, "A"
        elif case == "abrupt":
            truth, ctx = {"A": 0 if t < SHIFT_AT else 1}, "A"
        elif case == "recurrent":
            truth, ctx = {"A": 0 if t < SHIFT_AT or t >= RETURN_AT else 1}, "A"
        elif case == "context_interleave":
            truth = {"A": 0, "B": 1}
            ctx = "A" if t % 2 == 0 else "B"
        elif case == "local_shift_interleave":
            truth = {"A": 0 if t < SHIFT_AT else 1, "B": 1}
            ctx = "A" if t % 2 == 0 else "B"
        else:
            raise ValueError(case)

        actual = truth[ctx]
        observed = actual
        if case == "transient" and 80 <= t < 85:
            observed = 1 - observed
        elif rng.random() < NOISE:
            observed = 1 - observed

        correct[ctx].append(int(active[ctx] == actual))
        q = evidence[ctx]
        q.append(observed)
        if len(q) == WINDOW and sum(v != active[ctx] for v in q) >= THRESHOLD:
            candidate = 1 if sum(q) > len(q) / 2 else 0
            if candidate != active[ctx]:
                old = active[ctx]
                archive[ctx].append({"rule": old, "valid_until_step": t,
                                     "reason": "persistent prediction mismatch"})
                active[ctx] = candidate
                events.append({"context": ctx, "step": t, "from": old, "to": candidate})
                q.clear()
                if ctx == "A" and case in ("abrupt", "local_shift_interleave"):
                    if first is None and t >= SHIFT_AT:
                        first = t
                if ctx == "A" and case == "recurrent" and t >= SHIFT_AT:
                    if first is None:
                        first = t
                    elif t >= RETURN_AT and returned is None:
                        returned = t

    vals = [v for seq in correct.values() for v in seq]
    avg = lambda x: statistics.mean(x) if x else None
    return {
        "case": case, "events": len(events),
        "event_steps": [e["step"] for e in events],
        "event_contexts": [e["context"] for e in events],
        "accuracy_all": avg(vals), "accuracy_A": avg(correct["A"]),
        "accuracy_B": avg(correct["B"]),
        "false_adaptation": int(case in ("stable", "transient") and bool(events)),
        "detection_delay": first - SHIFT_AT if first is not None else None,
        "return_detection_delay": returned - RETURN_AT if returned is not None else None,
        "archive_entries": sum(map(len, archive.values()))
    }

def main():
    cases = ["stable", "transient", "abrupt", "recurrent",
             "context_interleave", "local_shift_interleave"]
    rows = [simulate(c, s) for c in cases for s in range(SEEDS)]
    summary = {
        "benchmark": "context-aware memory change detection",
        "synthetic_only": True,
        "parameters": {"seeds_per_case": SEEDS, "steps": STEPS,
            "shift_at": SHIFT_AT, "return_at": RETURN_AT,
            "observation_noise": NOISE, "evidence_window": WINDOW,
            "mismatch_threshold": THRESHOLD},
        "cases": {}
    }
    for c in cases:
        group = [r for r in rows if r["case"] == c]
        delays = [r["detection_delay"] for r in group if r["detection_delay"] is not None]
        back = [r["return_detection_delay"] for r in group if r["return_detection_delay"] is not None]
        summary["cases"][c] = {
            "runs": len(group),
            "mean_accuracy": statistics.mean(r["accuracy_all"] for r in group),
            "mean_accuracy_A": statistics.mean(r["accuracy_A"] for r in group),
            "mean_accuracy_B": (statistics.mean(r["accuracy_B"] for r in group)
                                if c in ("context_interleave", "local_shift_interleave") else None),
            "runs_with_any_adaptation": sum(r["events"] > 0 for r in group),
            "mean_adaptation_events": statistics.mean(r["events"] for r in group),
            "false_adaptation_runs": sum(r["false_adaptation"] for r in group),
            "detection_rate": len(delays) / len(group) if c in
                ("abrupt", "recurrent", "local_shift_interleave") else None,
            "mean_detection_delay_steps": statistics.mean(delays) if delays else None,
            "return_detection_rate": len(back) / len(group) if c == "recurrent" else None,
            "mean_return_detection_delay_steps": statistics.mean(back) if back else None
        }
    with open("memory_change_detection_2026-12-13-summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    with open("memory_change_detection_2026-12-13-runs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
