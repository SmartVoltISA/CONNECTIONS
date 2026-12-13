# TWO-AGENT COMPETITION: RECIPROCAL MEMORY AND ROUTE DIFFERENTIATION
Date: 2026-12-13
Status: EXECUTED LOCALLY / REPRODUCIBLE SCRIPT STORED / RESEARCH RESULT

## Research question
Can two agents with identical goals and identical decision rules develop different, persistent routes when each remembers the other agent's use of shared connections?

## Model
- Fixed 9x9 four-neighbour grid.
- Vertical barrier at column 4; passages at rows 1 and 7.
- Both agents start at (4,0), target (4,8).
- Avoidance route cost: 1 + alpha * ln(1 + remembered_load(edge)).
- Independent stochastic perturbation during initial phase: Gamma(shape=1, scale=0.18) added to each edge cost.
- Memory decays multiplicatively by 0.94 per episode.
- Simultaneous decisions: both routes are selected from pre-episode memory snapshots; memory is updated only after both paths are chosen.
- No assigned roles, different goals, different utility functions, or different route preferences.

## Memory modes
1. none: no memory.
2. self: each agent penalizes edges from its own previous routes.
3. competition: each agent penalizes edges used by the other agent; reciprocal agent-indexed memory.
4. shared_positive: both agents are attracted to a common positive trail; edge cost decreases with shared use.

Competition is not a single undifferentiated shared-memory pool. It is reciprocal memory: agent A stores B's route history, and B stores A's route history. Both use the same update rule.

## Protocol
Main comparison: 200 seeds per mode; 80 noisy episodes followed by 40 zero-noise episodes while the same memory interaction continues.
Parameters: alpha=0.60, decay=0.94, noise=0.18.
Total main runs: 800 (200 x 4 modes).

Primary metric: Jaccard distance between agents' final route edge sets (0 = identical; 1 = disjoint).
Post-noise persistence: mean cross-agent Jaccard distance over post-intervention episodes 11–40.
Secondary metric: number of distinct edges used by both agents during the final 20 post-intervention episodes.

Additional interventions:
- Freeze reciprocal memories after the noisy phase; remove noise and stop updating memory.
- Clear both memories; remove noise.
- Parameter robustness: competition mode, 100 seeds per each of 12 configurations: alpha in {0.1, 0.3, 0.6, 1.0}; decay in {0.85, 0.94, 0.99}. Total 1,200 sweep runs.

## Main results

| Mode | Final divergence after noisy phase | Divergence after zero-noise phase | Mean divergence over post-noise phase | Unique edges, final 20 post-noise episodes |
|---|---:|---:|---:|---:|
| none | 0.8389 | 0.0000 | 0.0000 | 14.00 |
| self memory | 0.8501 | 0.8736 | 0.8530 | 101.06 |
| reciprocal competition memory | 1.0000 | 1.0000 | 1.0000 | 28.07 |
| shared positive trail | 0.0552 | 0.0000 | 0.0000 | 14.00 |

All main values are means over 200 seeds. For competition, all 200/200 seeds had fully disjoint final routes, and all 200/200 remained fully disjoint during zero-noise continuation.

### Frozen-memory intervention
- Keep each agent's reciprocal memory frozen after the noisy phase, set noise to zero, and calculate routes: Jaccard distance = 1.0 in 200/200 seeds.
- Clear both memories and set noise to zero: both agents choose the same deterministic route; distance = 0.
- Corridor assignment under frozen memory: A uses passage row 7 and B row 1 in 103 seeds; A uses row 1 and B row 7 in 97 seeds. No fixed agent was assigned a particular corridor.

### Parameter sweep (100 seeds per configuration)
All 12 configurations produced:
- mean final cross-agent divergence = 1.0;
- mean post-noise divergence = 1.0;
- fraction with post-noise divergence > 0.5 = 1.0.

The result held across all tested alpha and decay values. This is robustness within this specific topology and model family, not proof of universality.

## Interpretation
1. Independent noise alone creates route differences, but without memory they collapse to the same deterministic route when noise is removed.
2. Shared positive trail memory synchronizes the agents in this model.
3. Private self-memory can preserve distinct routes because each agent's own history becomes a different constraint.
4. Reciprocal memory of the other agent's route produces complete anti-coordination in this two-corridor topology. The agents settle into opposite corridors and remain there even after noise is removed.
5. Initial random perturbations break symmetry; reciprocal competition amplifies and stabilizes that difference. The rules remain identical. Assignment of top/bottom corridor is balanced across seeds.

## Decision
SUPPORTED, WITH STRICT SCOPE:
In this fixed two-corridor graph, reciprocal memory plus symmetric congestion avoidance is sufficient for two initially identical agents to develop and maintain different routes. The memory acts as a path-dependent anchor; reciprocal avoidance turns that anchor into differentiation rather than synchronization.

This is not evidence of cognition, consciousness, physical matter, light, or a universal law. It is a result about a deliberately constructed route-choice system.

## Limitations
- The topology has exactly two strategically useful passages, making route separation relatively easy.
- One start/goal pair and one graph family.
- Noise is required to break exact initial symmetry; identical deterministic agents with identical initial states remain identical.
- Reciprocal memory is agent-indexed: each agent stores the other's path. It is not the same as one common scalar memory shared identically by both.
- No graph growth, rewiring, learning of goals, or external physical dynamics.

## Next experiment
Test whether the same mechanism produces differentiated roles on graphs with 3–5 alternative corridors, irregular bottlenecks, and dynamically changing capacity. Measure whether differentiation remains, whether agents split into more than two stable route families, and whether role assignment is reversible when the environment changes.
