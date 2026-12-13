# MEMORY CHANGE DETECTION — 2026-12-13

## Status
EXECUTED / SYNTHETIC TOY BENCHMARK

This experiment tests whether a context-scoped memory controller can detect persistent changes without treating short-lived disturbances as new rules. It does not model human memory, cognition, or LLM hallucinations.

## Preregistered question
Can a memory controller identify a persistent change in one context while resisting transient disturbances, avoiding false adaptation in stable contexts, keeping independent contexts separate, and retaining archived prior rules?

## Hypothesis
A context-local persistence detector using a bounded evidence window and a high mismatch threshold will adapt to persistent changes while limiting false adaptations.

## Null hypothesis
The detector cannot distinguish persistent regime changes from transient noise, or it adapts one context by contaminating another.

## Frozen parameters
- 500 deterministic seeds per scenario; 180 observations per run
- Observation noise: 5%
- Evidence window: 8 observations
- Change threshold: at least 7 mismatches in the 8-observation window
- First regime shift: step 80; return in recurrence test: step 130
- Two independent contexts: A and B; initial rules A -> 0, B -> 1

## Controller
Each context owns its own active rule and bounded evidence queue. When at least 7 of the latest 8 observations disagree with the active rule, the controller infers a candidate by majority vote, archives the previous rule with its last-valid step and reason, activates the candidate, and clears the evidence queue. The archived rule is not deleted.

## Results

| Scenario | Runs | Key result |
|---|---:|---|
| Stable context | 500 | 0 false adaptations |
| Transient disturbance (5 flipped observations) | 500 | 8 false adaptations (1.6%) |
| Abrupt persistent shift | 500 | 100% detected; mean delay 6.616 observations |
| Recurrent regime A -> B -> A | 500 | Both changes detected in 100%; mean delays 6.616 and 6.368 |
| Two interleaved stable contexts | 500 | 100% accuracy; no cross-context adaptation |
| A changes while B remains stable, interleaved | 500 | A change detected in 100%; mean delay 13.092 global steps; B accuracy 100% |

Aggregate metrics are stored in the adjacent CSV and JSON files. The Python script can regenerate the full per-run CSV locally.

## Interpretation
Old rules can remain archived while only the active rule drives current predictions. Change detection is local to a context. Persistent mismatch can move an old rule into history and activate a new one. A returning regime can be detected as another change.

The transient-disturbance control is not perfect: 8 of 500 runs adapted during the five-observation disturbance, because random noise occasionally pushed the 8-observation window over the 7-mismatch threshold. This false-adaptation rate is part of the result.

## Limitations
- Binary labels and hand-designed contexts only.
- Regime shifts are clean and abrupt.
- The detector is a simple threshold rule, not a learned change-point model.
- No semantic context inference, source reliability, confidence calibration, or memory-capacity pressure.
- This does not establish that the mechanism prevents hallucinations.
- Results are conditional on frozen parameters; other thresholds and noise levels require a separate sweep.

## Decision
Keep this architecture as a candidate, not a proven universal solution.

Next: sweep window size, threshold, and noise; test gradual drift and ambiguous contexts; measure detection-delay/false-adaptation trade-offs. Add source reliability only after the baseline is stable.

## Reproduction
Run `python memory_change_detection_2026-12-13.py`.
