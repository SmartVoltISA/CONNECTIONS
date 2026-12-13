# MEMORY OBSOLESCENCE PREDICTION — 2026-12-13

## Status
EXECUTED / SYNTHETIC TOY BENCHMARK / SCRIPT RE-RUN SUCCESSFULLY

This experiment tests an early-warning signal for a memory rule that is gradually becoming unreliable. It does not model human memory, cognition, consciousness, or LLM hallucinations.

## Preregistered question
Can a trend-based warning identify that an active rule is approaching obsolescence before a reactive detector switches after observed evidence has crossed a majority boundary?

## Hypothesis
A trend-based warning can provide useful lead time, but it will introduce false warnings under stable noise and transient disturbances. Therefore, a warning must not itself replace the active rule.

## Null hypothesis
The trend warning provides no useful lead time over a reactive rolling-window detector, or its false-warning rate is too high to justify a separate warning state.

## Frozen setup
- 1,000 seeds per scenario; 3,000 runs total.
- 220 observations per run; 5% observation noise except for the transient disturbance.
- Initial active rule predicts state 0.
- Stable: old-rule correctness remains 95%.
- Transient: old-rule correctness drops temporarily to 25% for 15 observations, then returns to 95%.
- Gradual: old-rule correctness decreases linearly from 95% to 5% over 100 observations, beginning at step 60.
- Latent majority boundary: step 110.
- Reactive baseline: switch when the last 16 observations contain less than 50% support for the old rule.
- Trend warning: linear regression over the last 32 observations; forecast crossing of 50% within 30 observations; negative slope below -0.008; condition persists for 8 consecutive updates.
- The warning is an alert only. It does not automatically change the active rule.

## Results

| Scenario | Trend warning rate | Reactive switch rate | Mean warning step | Mean reactive switch step |
|---|---:|---:|---:|---:|
| Gradual drift | 37.2% | 100.0% | 80.9 | 115.5 |
| Stable | 7.8% | 0.0% | — | — |
| Transient disturbance | 7.4% | 94.4% | — | 100.3 |

Among gradual-drift runs where the trend warning fired, mean warning lead relative to the latent majority boundary was 29.1 observations. The warning fired in only 37.2% of gradual-drift runs, so this lead time is conditional on successful warning, not a universal guarantee.

False trend warnings occurred in 7.8% of stable runs and 7.4% of transient runs. The reactive detector switched incorrectly in 94.4% of transient runs.

## Interpretation
The trend channel can provide advance warning in some gradual-drift runs. It is not reliable enough to govern memory by itself: it missed most gradual-drift runs under the conservative settings and produced false warnings in stable and transient conditions. This does not establish general prediction; it estimates a near-term crossing under a synthetic data-generating process.

## Decision
Do not let a forecast directly overwrite the active memory rule. Keep three distinct states:
1. ACTIVE — currently supported rule used for ordinary decisions.
2. WARNING / QUARANTINE — evidence suggests weakening reliability; increase checking and reduce influence, but do not replace the rule.
3. REVALIDATED / REPLACED — only after independent confirmation that the new rule is persistent and context-matched.

Next: test a two-stage warning/confirmation controller across noise levels, ramp rates, and disturbance durations.

## Reproduction
Run `python memory_obsolescence_prediction_2026-12-13.py`.
