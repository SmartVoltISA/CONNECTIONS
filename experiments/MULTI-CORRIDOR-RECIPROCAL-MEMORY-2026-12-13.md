# MULTI-CORRIDOR TEST: RECIPROCAL MEMORY AS A PATH ANCHOR
Date: 2026-12-13
Status: EXECUTED LOCALLY / SCRIPT AND AGGREGATES STORED

## Question
Does reciprocal memory still produce differentiated routes when the graph has more than two possible passages, and how strong must the avoidance response be?

## Model
- 11x11 four-neighbour grid.
- Vertical barrier at column 5.
- Start (5,0), goal (5,10).
- Corridor sets:
  - 3 corridors: passage rows [1,5,9]
  - 4 corridors: [1,3,7,9]
  - 5 corridors: [1,3,5,7,9]
- Each agent stores the other agent's route edges.
- Edge cost: 1 + alpha * ln(1 + other_agent_memory(edge)).
- Memory decay is multiplicative per episode.
- Initial phase: 80 episodes with independent Gamma(1, 0.18) edge noise.
- Post phase: 40 episodes with noise removed, but reciprocal memory continues updating.
- Both agents use identical rules and see pre-episode memory snapshots; memory updates occur after both choose.

## Conditions
- 3-corridor alpha sweep: alpha = 0.6, 1.0, 1.5, 2.0, 3.0, 4.0; decay=0.94; 100 seeds each.
- 3-corridor decay check: alpha=1.5; decay=0.85 and 0.99; 100 seeds each.
- 4- and 5-corridor tests: alpha=0.6; decay=0.94; 100 seeds each.
- No-memory deterministic post-noise controls for each topology: 100 seeds each.
- 13 condition groups x 100 seeds = 1,300 condition-seed evaluations.

## Results

| Topology / condition | Distinct passage assignment | Frozen-memory route distance | Post-noise route distance |
|---|---:|---:|---:|
| 3 corridors, alpha 0.6, decay 0.94 | 0/100 | 0.9091 | 0.9091 |
| 3 corridors, alpha 1.0, decay 0.94 | 69/100 | 0.9718 | 0.9718 |
| 3 corridors, alpha 1.5, decay 0.94 | 100/100 | 1.0000 | 1.0000 |
| 3 corridors, alpha 2.0, decay 0.94 | 100/100 | 1.0000 | 1.0000 |
| 3 corridors, alpha 3.0, decay 0.94 | 100/100 | 1.0000 | 1.0000 |
| 3 corridors, alpha 4.0, decay 0.94 | 100/100 | 1.0000 | 1.0000 |
| 3 corridors, alpha 1.5, decay 0.85 | 99/100 | 0.9991 | 0.9909 |
| 3 corridors, alpha 1.5, decay 0.99 | 100/100 | 1.0000 | 1.0000 |
| 4 corridors, alpha 0.6, decay 0.94 | 100/100 | 1.0000 | 1.0000 |
| 5 corridors, alpha 0.6, decay 0.94 | 100/100 | 1.0000 | 1.0000 |

For the 3-corridor case at alpha=0.6, both agents crossed at the central passage (row 5) in all 100 seeds, even though their detailed edge routes were substantially different (Jaccard distance 0.9091). Thus edge-level route differentiation does not necessarily mean corridor-level specialization.

At alpha=1.0, 69% of seeds selected different passages. At alpha>=1.5, all seeds selected different passages. With 4 or 5 corridors, alpha=0.6 was already sufficient for passage separation in all seeds.

Decay check at alpha=1.5 retained near-complete or complete separation at both 0.85 and 0.99.

No-memory controls converged to the same deterministic shortest corridor in all 100 seeds for each topology (post-noise distance 0).

## Interpretation
1. Reciprocal memory is not merely storing a past route. It changes the future cost landscape for the other agent.
2. Differentiation depends on the ratio between memory penalty and the cost of alternative routes. In the 3-corridor graph, weak avoidance caused both agents to use the central passage; stronger avoidance pushed them into separate passages.
3. In 4- and 5-corridor graphs, the tested penalty was already sufficient to produce distinct passage choices.
4. Initial noise selects which agent takes which route. The interaction stabilizes the assignment; it does not encode a fixed A/B role.
5. A memory anchor can preserve a difference, but whether it creates a new corridor-level role depends on topology and interaction strength.

## Decision
SUPPORTED WITH BOUNDARIES:
Reciprocal agent-indexed memory can stabilize differentiated routes on graphs with 3–5 passages. The threshold for passage-level separation depends on the available alternatives and the strength of the memory penalty.

Not established:
- a universal law of self-organization;
- differentiation without any symmetry-breaking perturbation;
- spontaneous generation of new graph edges or topology;
- cognition, consciousness, or physical interpretation.

## Next falsifiable test
Replace the static barrier with changing capacity: periodically close, reopen, or narrow corridors. Test whether agents can reassign roles, whether old memory becomes maladaptive, and how quickly memory decay permits adaptation. This will test whether memory is a useful anchor or a source of rigidity.
