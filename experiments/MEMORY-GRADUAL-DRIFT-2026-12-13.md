# MEMORY GRADUAL DRIFT — 2026-12-13

## Status
EXECUTED / REPRODUCIBLE SYNTHETIC BENCHMARK

This benchmark tests an online memory controller under gradual context drift. It does not model human memory, consciousness, or LLM hallucinations.

## Preregistered question
Can a context-scoped memory controller detect a slowly changing rule while balancing:
- false adaptation under stable noise;
- false adaptation after temporary disturbances;
- premature switching before the underlying decision boundary changes;
- delayed adaptation after a persistent change?

## Hypothesis
A longer evidence window and stricter mismatch threshold will reduce false adaptation to temporary disturbances, but increase adaptation delay during gradual drift.

## Null hypothesis
Window size and threshold do not create a measurable trade-off between transient resistance and gradual-drift adaptation.

## Frozen design
- 1,000 deterministic seeds per parameter cell.
- 300 observations per run.
- Observation noise levels: 5%, 10%, 15%.
- Windows: 8 and 16 observations.
- Thresholds: 75% and 87.5% of the window (rounded up).
- Stable control: no regime change.
- Transient controls: temporary reversal lasting 5, 10, or 15 observations.
- Gradual drift: probability of the new state increases linearly from noise to 1-noise, beginning at observation 60; drift durations 20, 60, or 120 observations.
- Initial active rule is state 0.
- The controller switches active rule when the number of mismatches in its rolling evidence window reaches the threshold. The old rule is conceptually retained in history; only the active rule changes.

Total: 84 aggregate cells and 84,000 simulated runs.

## Key results

### 1. Stable and transient controls
For the strict 16-observation / 14-mismatch policy at 15% noise:
- Stable control false-adaptation rate: 0.0%.
- A 10-observation temporary reversal caused false adaptation in 0.5% of runs.

At 5% noise, the same policy had 0.0% false adaptation for a 10-observation reversal.

### 2. Slow drift: 120-observation ramp, 5% noise

| Window / threshold | Valid detection | Premature switch | Mean delay after midpoint | Error after midpoint |
|---|---:|---:|---:|---:|
| 8 / 6 | 66.3% | 33.7% | 13.3 observations | 7.2% |
| 16 / 12 | 97.7% | 2.3% | 27.4 observations | 14.9% |
| 16 / 14 | 100.0% | 0.0% | 44.7 observations | 24.9% |

The fixed old rule had 100% error after the midpoint in this constructed scenario, because the new state then became the majority state. The adaptive controller reduced that error, but the strictest setting paid for stability with a longer delay.

### 3. Main trade-off
- Shorter/lower thresholds react faster, but temporary disturbances can trigger a switch.
- Longer/higher thresholds resist short disturbances, but remain attached to an obsolete rule longer.
- Gradual drift can trigger a switch before the midpoint. This is counted as a premature switch relative to the instantaneous majority rule, even if it might look like early trend anticipation.

## Interpretation
The hypothesis is supported in this synthetic benchmark: memory revalidation has a measurable speed-versus-stability trade-off. A single fixed threshold is unlikely to be best across all noise and drift conditions.

A more promising architecture is a two-timescale controller:
1. a fast evidence channel that marks a possible context change without immediately replacing the active rule;
2. a slower confirmation channel that validates persistence before changing the active rule;
3. a context-local archive that keeps the prior rule and its validity interval;
4. a quarantine state for uncertain transitions.

This two-stage controller is a design proposal only; it has not yet been tested here.

## Limitations
- Binary states and synthetic probability ramps only.
- The context is supplied to the model; the model does not infer semantic context.
- Only abrupt transient reversals and linear gradual ramps are tested.
- The controller uses a simple rolling mismatch threshold, not a statistically calibrated change-point detector.
- No source credibility, conflicting evidence, memory capacity, or real-world task utility is modeled.
- Results depend on the tested parameter grid and should not be generalized to humans or LLMs.

## Decision
Do not select one threshold as universal. Retain the fast/slow two-stage controller as the next candidate, and preregister its comparison against the single-window baseline.

## Reproduction
```bash
python memory_gradual_drift_2026-12-13.py
```
