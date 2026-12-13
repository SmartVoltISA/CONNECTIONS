# TWO AGENTS: SYMMETRY, SHARED MEMORY AND SPONTANEOUS DIFFERENTIATION
Date: 2026-12-13
Status: EXECUTED / RESEARCH RESULT / NOT A GENERAL LAW

## Research question
Can two initially identical agents develop different, persistent route strategies solely through interaction and shared memory, without assigning different goals or policies?

## Model
- Fixed 9x9 four-neighbour grid.
- A vertical barrier at column 4, with passages at rows 1 and 7.
- Both agents start at (4,0) and target (4,8).
- Both use the same route-selection rule and the same shared-memory snapshot at the beginning of each episode.
- Route choice uses Dijkstra over edge costs: max(0.05, 1 - alpha * ln(1 + shared_edge_memory)) plus independent Gamma(1, noise) perturbation per edge.
- Shared memory decays by 0.94 per episode.
- Both agents choose routes independently against the same pre-episode snapshot; memory is updated only after both routes are complete. This avoids a fixed first-mover advantage.
- There is no agent-specific reward, role, goal, policy, or private memory.

## Protocol and controls
Confirmatory series: 200 seeds x 80 episodes for each condition (800 runs total).
Noise scale: 0.18.
Conditions:
1. no_memory: no shared-memory influence.
2. shared_trail alpha=0.10.
3. shared_trail alpha=0.35.
4. shared_trail alpha=0.65.

Primary metric: cross-agent Jaccard distance between final episode routes (0 = identical edge sets; 1 = no shared edges).
Secondary metrics:
- within-agent route variability, mean pairwise Jaccard distance over the final 20 episodes;
- number of unique edges used in the final 20 episodes;
- post-intervention distance after freezing shared memory and setting noise to zero.

The pilot run informed the parameter grid. Therefore this is a transparently reported confirmatory series following a pilot, not a blind preregistration.

## Results

| Condition | n | Final cross-agent distance | 95% CI | Within-agent variability | Unique edges, final 20 episodes | Nonzero post-noise differences |
|---|---:|---:|---:|---:|---:|---:|
| no_memory | 200 | 0.8389 | [0.8137, 0.8641] | 0.8504 | 90.225 | 0/200 |
| shared_trail alpha=0.10 | 200 | 0.4469 | [0.4213, 0.4724] | 0.4160 | 30.525 | 0/200 |
| shared_trail alpha=0.35 | 200 | 0.0000 | [0.0000, 0.0000] | 0.00025 | 14.040 | 0/200 |
| shared_trail alpha=0.65 | 200 | 0.0878 | [0.0594, 0.1161] | 0.0777 | 15.675 | 0/200 |

All final routes had length 14 in this topology.

## Interpretation
1. Independent noise without shared memory produces high route divergence, but this is not specialization: it disappears when noise is removed.
2. Weak shared reinforcement reduces, but does not eliminate, route divergence.
3. At alpha=0.35, shared reinforcement synchronizes the agents: final route divergence is zero in all 200 seeds.
4. At alpha=0.65, divergence remains small and variable; it does not become persistent.
5. After freezing memory and removing noise, both agents select the same route in all 800 runs.

## Decision
HYPOTHESIS NOT SUPPORTED for this model:
shared positive trail reinforcement does not produce stable spontaneous differentiation between initially identical agents.

Supported narrower result:
shared positive memory can act as a coordination mechanism, suppressing independent route variation. Its effect depends on reinforcement strength.

No evidence here establishes general emergence, cognition, physical matter, light, or a universal law. This is a constructed route-choice model on a fixed graph.

## Limitations
- One topology, one start/goal pair, one memory-decay value, and one noise scale.
- The graph does not grow or rewire.
- The model has no learning of goals, no agent-specific internal state, and no external environment beyond edge costs.
- The parameter sweep is small and was selected after a pilot.
- The post-intervention test asks whether the two deterministic agents remain different under identical inputs; in this symmetric setup they are expected to converge. This is a test of persistence, not a proof that all forms of specialization are impossible.

## Next falsifiable test
If pursuing spontaneous differentiation, test a different symmetric interaction mechanism (for example, shared congestion/competition rather than positive trail reinforcement), with the same simultaneous-update protocol and matched controls. Keep it a separate model family; do not retrofit this result.
