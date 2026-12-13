# MEMORY ANCHOR: TEMPORAL INTERFERENCE AND FORGETTING
Date: 2026-12-13
Status: EXECUTED LOCALLY / TOY MODEL / NOT A COGNITIVE MODEL

## Question
What happens when a system repeatedly retrieves a past association after the environment changes, and how does memory aging affect the transfer of stale information into the present?

## Model
A deliberately minimal sequential association model:
- One recurring cue.
- Before the change point, the cue is associated with outcome 0 for 100 consecutive observations.
- After the change point, the same cue is associated with outcome 1 for 100 observations.
- At every time step, the system retrieves the outcome with the largest weighted memory vote.
- A tie is resolved in favor of the older outcome (0), making the no-decay case explicit and conservative.
- No observation noise, no partial cues, no semantic structure, and no learning beyond storing each new event.

This is a toy model of stale-association interference, not a model of a language model or human memory.

## Memory policies
1. No decay: every stored event keeps weight 1 forever.
2. Exponential decay: each trace weight is exp(-age/tau), with tau in {5,10,20,40,80}.
3. Finite window: only the latest W events are retrievable, W in {5,10,20,40,80}.

## Metrics
- Post-change error fraction: fraction of the 100 new-regime steps for which retrieval returns the old outcome.
- Adaptation delay: first step after the change at which the next 10 consecutive retrievals are correct.
- If no 10-step correct run occurs, adaptation delay is NOT REACHED.

## Results

| Policy | Parameter | Post-change error fraction | First stable correct retrieval |
|---|---:|---:|---:|
| No decay | — | 1.00 | Not reached |
| Exponential | tau=5 | 0.03 | 4 |
| Exponential | tau=10 | 0.06 | 7 |
| Exponential | tau=20 | 0.13 | 14 |
| Exponential | tau=40 | 0.26 | 27 |
| Exponential | tau=80 | 0.43 | 44 |
| Finite window | W=5 | 0.02 | 3 |
| Finite window | W=10 | 0.05 | 6 |
| Finite window | W=20 | 0.10 | 11 |
| Finite window | W=40 | 0.20 | 21 |
| Finite window | W=80 | 0.40 | 41 |

The run is deterministic; repeated random seeds would not add independent information and were not used.

## Interpretation
1. With permanent equal-weight traces, the old regime continues to dominate the vote throughout the tested new regime. The system fails to adapt.
2. Exponential aging allows the new regime to overcome old associations. Longer time constants preserve more history but increase stale-response errors and adaptation delay.
3. A finite retrieval window adapts faster at the cost of discarding older episodes entirely.
4. This demonstrates a basic tradeoff in the toy model: persistence versus adaptability.
5. It does not establish that every memory must be erased. It establishes that a memory system exposed to changing conditions needs a mechanism for reducing the decision influence of obsolete associations.

## Important design distinction
Do not equate forgetting with deletion:
- Archive: preserve the historical record with its timestamp and provenance.
- Retrieval weight: control how strongly the record influences current inference.
- Validity interval: record when the claim was observed or believed to hold.
- Revalidation: increase current influence only when fresh evidence supports it.
- Conflict handling: keep contradictory observations as time-separated records rather than merging them into one timeless fact.

## Relevance to hallucination risk
A system may retrieve a familiar old association and use it to fill gaps in a new context. If it fails to distinguish historical memory, current observation, and prediction, it can present a stale inference as a current fact.
This is one plausible source of memory-related error, not a complete explanation of language-model hallucinations.

## Decision
SUPPORTED IN THIS TOY MODEL:
Permanent memory influence creates temporal interference after a regime change. Aging or bounded retrieval influence reduces the interference, with a measurable retention/adaptation tradeoff.

## Next test
Use multiple cues and contexts, include repeated confirmation and contradiction, and compare:
- raw age-based decay;
- relevance-sensitive decay;
- confidence and source reliability;
- timestamped validity intervals;
- archived-but-not-active memories.
The key question is whether the system can preserve old knowledge without allowing it to impersonate present evidence.
