# MEMORY REGULATOR BENCHMARK
Date: 2026-12-13
Status: EXECUTED LOCALLY / DETERMINISTIC TOY BENCHMARK / NOT A COGNITIVE MODEL

## Question
Can memory preserve historical records while reducing the influence of stale, unreliable, repeated, or context-inappropriate memories on present decisions?

## Preregistered hypothesis
H1: A regulator combining temporal decay, importance, criticality, source reliability, bounded confirmation reinforcement, and context/validity checks will pass more defined scenarios than policies based only on age, repetition, or permanent retention.

## Null hypothesis
H0: The adaptive regulator will not outperform simpler policies on the defined scenarios, or it will fail at least one required retention/adaptation test.

## Separate dimensions
- Retention: whether the historical record remains stored.
- Retrieval: whether a record is eligible for the current query.
- Influence: its weight in the current decision.
- Confidence: reliability of the claim and source.
- Validity: whether the claim still applies in time.
- Context: the domain or conditions under which the claim applies.

The benchmark changes retrieval influence, not archive existence. No historical record is deleted.

## Policies
1. no_decay: permanent equal temporal weight.
2. age_only: exponential decay with tau=25.
3. frequency_only: repetition reinforcement capped at 4x, without temporal decay.
4. adaptive: temporal decay depending on importance and criticality; criticality floor; source reliability; importance weighting; bounded logarithmic confirmation reinforcement.
5. validity_context: explicit validity expiration and context filtering, with bounded confirmation reinforcement. It receives an explicit expired marker for the old regime after the change; it does not infer expiration by itself.

## Scenarios and pass conditions
1. Regime switch: 100 old-regime A records followed by 21 newer B records. Pass if B has greater total influence.
2. Repeated falsehood: one weakly supported claim repeated 100 times versus one well-sourced correction. Repetitions are counted on one claim, not misrepresented as 100 independent sources. Pass if the verified correction wins.
3. Rare critical fact: one old, reliable, high-consequence record. Pass if influence remains >= 0.25.
4. Stable verified rule: 15 older records with repeated confirmation. Pass if combined influence remains >= 1.
5. Context mismatch: winter-only and summer rules are queried in summer. Pass if the summer rule wins and the winter-only record is excluded.

## Results
| Policy | Regime switch | Repeated falsehood | Rare critical fact | Stable rule | Context mismatch | Total |
|---|---:|---:|---:|---:|---:|---:|
| no_decay | FAIL | PASS | PASS | PASS | PASS | 4/5 |
| age_only | PASS | PASS | FAIL | PASS | PASS | 4/5 |
| frequency_only | FAIL | FAIL | PASS | PASS | PASS | 3/5 |
| adaptive | PASS | PASS | PASS | PASS | PASS | 5/5 |
| validity_context | PASS* | PASS | PASS | PASS | PASS | 5/5 |

*Validity_context passes the regime-switch test because the old rule is explicitly marked expired. This is a metadata dependency: without reliable expiry/revalidation events, the policy cannot know that the old regime ended.

## Adaptive policy (toy formula)
- base = reliability * source_quality * (0.25 + 0.75 * importance)
- tau = 5 + 70 * criticality + 12 * importance
- temporal = 0.02 + 0.98 * exp(-age / tau)
- reinforcement = min(1 + 0.12 * ln(confirmations), 1.5)
- if criticality >= 0.9, temporal is floored at 0.75
- influence = base * temporal * reinforcement

A record receives zero influence if its context does not match the query (unless context is general) or validity is marked expired.

This is a hand-designed benchmark rule, not a learned or optimized algorithm. Parameters require sensitivity analysis.

## Interpretation
- Permanent retention lets stale information dominate after a regime change.
- Age-only decay adapts but can suppress a rare critical fact.
- Frequency-only reinforcement can turn repetition into apparent authority.
- The adaptive policy passed all five constructed tests by balancing recency, importance, criticality, source quality, and bounded confirmation.
- The validity/context policy also passed, but only because the old regime was explicitly marked expired.

## Limitations
- Deterministic synthetic cases; no random seeds or statistical confidence intervals are relevant to this exact run.
- Only five scenario families and one parameterization.
- No semantic retrieval, partial context, adversarial prompt, correlated sources, multi-hop reasoning, or LLM generation.
- This does not prove a mechanism of human memory or explain hallucinations.
- A claim repeated by many genuinely independent, high-quality sources differs from repetition by one source; the current falsehood test models the latter.

## Decision
PRELIMINARY SUPPORT for the design hypothesis within this toy benchmark only. Next: test parameter sensitivity, source independence, conflicting evidence, partial context, and revalidation after a second regime change.

## Reproduction
Run: python memory_regulator_benchmark_2026-12-13.py
The script writes CSV and JSON outputs and asserts the expected pass counts.
