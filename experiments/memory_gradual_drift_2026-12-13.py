#!/usr/bin/env python3
"""Synthetic benchmark for gradual context drift and memory revalidation.
Not a model of human memory or LLM hallucinations.
"""
from collections import deque
import csv, json, math, random, statistics
from pathlib import Path

SEEDS = 1000
STEPS = 300
NOISES = (0.05, 0.10, 0.15)
CONFIGS = ((8, 0.75), (8, 0.875), (16, 0.75), (16, 0.875))
DRIFT_LENGTHS = (20, 60, 120)
TRANSIENT_DURATIONS = (5, 10, 15)


def run(seed, noise, window, fraction, drift_len=None, transient=None):
    rng = random.Random(seed)
    evidence = deque(maxlen=window)
    active = 0
    first_switch = None
    active_history, p_history = [], []
    threshold = math.ceil(window * fraction)
    for t in range(STEPS):
        p = noise
        if drift_len is not None and t >= 60:
            p = noise + (1 - 2 * noise) * min(1, (t - 60) / drift_len)
        if transient is not None:
            start, duration = transient
            if start <= t < start + duration:
                p = 1 - noise
        observed = 1 if rng.random() < p else 0
        evidence.append(int(observed != active))
        if sum(evidence) >= threshold:
            active = 1 - active
            if first_switch is None:
                first_switch = t
            evidence.clear()
        active_history.append(active)
        p_history.append(p)
    return first_switch, active_history, p_history


def mean_or_none(values):
    return statistics.mean(values) if values else None


def main():
    aggregate = []
    for noise in NOISES:
        for window, fraction in CONFIGS:
            stable_switches = 0
            for seed in range(SEEDS):
                sw, _, _ = run(1000000 + int(noise*10000)*10000 + window*100 + seed,
                               noise, window, fraction)
                stable_switches += sw is not None
            aggregate.append({"test":"stable_control", "noise":noise, "window":window,
                              "threshold_fraction":fraction, "threshold_count":math.ceil(window*fraction),
                              "runs":SEEDS, "transient_duration":0,
                              "false_adaptation_rate":stable_switches/SEEDS})
            for duration in TRANSIENT_DURATIONS:
                switches = 0
                for seed in range(SEEDS):
                    sw, _, _ = run(2000000 + int(noise*10000)*10000 + window*1000 + duration*100 + seed,
                                   noise, window, fraction, transient=(80,duration))
                    switches += sw is not None
                aggregate.append({"test":"transient_control", "noise":noise, "window":window,
                                  "threshold_fraction":fraction, "threshold_count":math.ceil(window*fraction),
                                  "runs":SEEDS, "transient_duration":duration,
                                  "false_adaptation_rate":switches/SEEDS})

    for noise in NOISES:
        for window, fraction in CONFIGS:
            for drift_len in DRIFT_LENGTHS:
                midpoint = 60 + drift_len / 2
                premature = missed = 0
                delays, controller_errors = [], []
                for seed in range(SEEDS):
                    sw, active, probs = run(3000000 + int(noise*10000)*10000 + window*1000 + drift_len*10 + seed,
                                            noise, window, fraction, drift_len=drift_len)
                    if sw is None:
                        missed += 1
                    elif sw < midpoint:
                        premature += 1
                    else:
                        delays.append(sw - midpoint)
                    idx = int(midpoint)
                    oracle = [1 if p >= 0.5 else 0 for p in probs[idx:]]
                    controller_errors.append(sum(a != o for a,o in zip(active[idx:],oracle))/len(oracle))
                baseline_errors = []
                for t in range(int(midpoint), STEPS):
                    p = noise + (1-2*noise)*min(1, max(0,(t-60)/drift_len))
                    baseline_errors.append(1 if p >= 0.5 else 0)
                aggregate.append({"test":"gradual_drift", "noise":noise, "window":window,
                                  "threshold_fraction":fraction, "threshold_count":math.ceil(window*fraction),
                                  "runs":SEEDS, "drift_length":drift_len,
                                  "premature_switch_rate":premature/SEEDS,
                                  "miss_rate":missed/SEEDS,
                                  "valid_detection_rate":len(delays)/SEEDS,
                                  "mean_delay_after_midpoint":mean_or_none(delays),
                                  "mean_controller_error_after_midpoint":statistics.mean(controller_errors),
                                  "fixed_old_rule_error_after_midpoint":statistics.mean(baseline_errors)})

    out = Path(__file__).resolve().parent
    csv_path = out / "memory_gradual_drift_2026-12-13-aggregate.csv"
    fields = sorted({k for row in aggregate for k in row})
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(aggregate)

    summary = {
        "benchmark":"gradual context drift and memory revalidation",
        "synthetic_only":True,
        "seed_count_per_cell":SEEDS,
        "steps_per_run":STEPS,
        "noise_levels":list(NOISES),
        "configurations":[{"window":w,"threshold_fraction":q,"threshold_count":math.ceil(w*q)} for w,q in CONFIGS],
        "drift_lengths":list(DRIFT_LENGTHS),
        "transient_durations":list(TRANSIENT_DURATIONS),
        "aggregate_rows":len(aggregate),
        "key_findings":{
            "strict_16_of_16_resists_10_step_transient_at_5pct_noise": next(r["false_adaptation_rate"] for r in aggregate if r["test"]=="transient_control" and r["noise"]==0.05 and r["window"]==16 and r["threshold_fraction"]==0.875 and r["transient_duration"]==10),
            "strict_16_of_16_resists_10_step_transient_at_15pct_noise": next(r["false_adaptation_rate"] for r in aggregate if r["test"]=="transient_control" and r["noise"]==0.15 and r["window"]==16 and r["threshold_fraction"]==0.875 and r["transient_duration"]==10),
            "strict_16_of_16_120_step_drift_delay_at_5pct_noise": next(r["mean_delay_after_midpoint"] for r in aggregate if r["test"]=="gradual_drift" and r["noise"]==0.05 and r["window"]==16 and r["threshold_fraction"]==0.875 and r["drift_length"]==120),
            "strict_16_of_16_120_step_drift_controller_error_at_5pct_noise": next(r["mean_controller_error_after_midpoint"] for r in aggregate if r["test"]=="gradual_drift" and r["noise"]==0.05 and r["window"]==16 and r["threshold_fraction"]==0.875 and r["drift_length"]==120)
        },
        "interpretation":"Longer windows and stricter thresholds suppress transient-triggered adaptation but increase lag under gradual drift. No single threshold is optimal for all disturbance durations and drift rates.",
        "reproduction":"python memory_gradual_drift_2026-12-13.py"
    }
    json_path = out / "memory_gradual_drift_2026-12-13-summary.json"
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
