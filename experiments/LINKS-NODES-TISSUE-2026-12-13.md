# LINKS → NODES → TISSUE — 2026-12-13

## Hypothesis
Repeated local links can form persistent higher-order nodes; links between these nodes form a tissue-like graph; the tissue may feed back into micro-link formation.

## Operational definitions
30 base vertices. Weighted undirected links. Emergent node = k-clique-percolation cluster: triangles whose three edges each have weight >=0.50; triangles join the same node when sharing an edge. Tissue edge = at least one cross-link >=0.20 between two emergent nodes. Accepted interaction adds 0.22, capped at 1.5; every link weight decays by factor 0.9998 per step.

## Fixed run
3000 steps, 10 seeds per condition. Baseline reinforcement probability .14. Triadic closure candidate selection probability .70. Within-node feedback adds .18 to reinforcement probability. Cross-node tissue feedback adds .10. Node membership recomputed every 50 steps; metrics every 100.

## Conditions
- full: closure + within-node reinforcement + tissue feedback.
- no_tissue_feedback: closure + within-node reinforcement, no cross-node feedback.
- no_triadic_closure: random pair selection, feedback rules retained.
- neither: random pair selection, no cross-node feedback.

## Results (mean at step 3000)
| Condition | Emergent nodes | Node coverage | Tissue edges | Strong micro-links |
|---|---:|---:|---:|---:|
| full | 1.993 | 25.24% | 2.113 | 18.94 |
| no tissue feedback | 1.943 | 23.42% | 1.880 | 17.38 |
| no triadic closure | 0.107 | 1.07% | 0.040 | 8.19 |
| neither | 0.107 | 1.07% | 0.040 | 8.18 |

## Interpretation
Triadic closure is the dominant mechanism in this model: removing it nearly eliminates emergent nodes and tissue edges. Tissue-level feedback adds a smaller positive difference. The sequence is bidirectional, not strictly linear: micro-links create clique-nodes, node membership modifies later micro-link probabilities, and cross-node links form a tissue graph.

## Limitations
Exploratory toy graph, not biology, physics, spacetime, black holes, or matter. The node definition is chosen, not universal. Parameters were explored before this run, so this is not preregistered confirmation. It does not prove that physical links literally turn into matter.

## Decision
PARTIAL SUPPORT for the abstract architecture “links → nodes → tissue → feedback to links.” The strongest tested driver is triadic closure/local reinforcement; the tissue feedback effect is modest and needs validation.

## Next test
Freeze definitions and run a preregistered parameter sweep plus a density-preserving endpoint-shuffle negative control. Track node births/deaths, overlap, tissue connectivity, and robustness under edge deletion.
