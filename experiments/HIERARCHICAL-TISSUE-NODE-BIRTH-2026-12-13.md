# HIERARCHICAL TISSUE — NODE DEATH AND NEW NODE BIRTH
Date: 2026-12-13
Status: EXECUTED exploratory simulation; 30 seeds per condition.

## Question
After destroying an emergent node's internal structure while preserving external links, does the network rebuild the same node, create a replacement at the same location, or form new nodes elsewhere?

## Frozen operational definitions
- 30 elementary vertices; weighted undirected graph.
- Link decay: multiply all weights by 0.9998 per step.
- Reinforcement: +0.22 per accepted interaction, capped at 1.5.
- Base acceptance probability 0.14; within-node bonus +0.18; cross-node bonus +0.10.
- Triadic closure candidate selection probability 0.70.
- Emergent node: edge-sharing percolation cluster of triangles whose three edges have weight >=0.50.
- Tissue edge: at least one cross-link >=0.20 between two emergent nodes.
- 3600 steps; intervention at step 1800; measurements every 100 steps.
- Pre-damage target: largest detected node. At intervention, remove all its internal links >=0.50, preserving external links.
- 30 seeds per condition.

## Conditions
1. full: original triadic-closure dynamics continue after damage.
2. no_closure: after damage, pair selection becomes random; reinforcement and node/tissue feedback remain active.
3. frozen: after damage, neither new links nor decay occur.

## Node classification
- New-location node: best Jaccard overlap with any pre-damage node <0.25.
- Old-like node: best Jaccard overlap >=0.50.
- Target-site rebuilt node: Jaccard overlap with the destroyed target's vertex set >=0.50.
These are graph-set overlap criteria, not semantic identity.

## Results at step 3600 (mean over 30 seeds)
full:
- 3.133 emergent nodes
- 50.2% element coverage
- 3.000 tissue edges
- 2.300 new-location nodes
- 0.467 old-like nodes
- 0 target-site rebuilt nodes (threshold >=0.50)
- mean best overlap with pre-damage nodes 0.161
- mean maximum recovery of target members 19.9%

no_closure:
- 0.200 emergent nodes
- 2.1% element coverage
- 0 tissue edges
- 0.067 new-location nodes
- 0.133 old-like nodes
- 0 target-site rebuilt nodes
- mean best overlap 0.133
- target member recovery 0%

frozen:
- 1.100 emergent nodes
- 11.3% element coverage
- 0.433 tissue edges
- 0 new-location nodes
- 1.100 old-like nodes
- 0 target-site rebuilt nodes
- mean best overlap 0.600
- target member recovery 0.7%

Pre-damage mean: 1.9 nodes; target node mean size 2.67 vertices; mean removed internal links 3.07. Small graph sizes and small node memberships make these results sensitive to operational thresholds.

## Interpretation
- In the full condition, the system forms more emergent nodes and tissue links after damage, but these nodes mostly have low overlap with the previous node memberships. This is evidence of new structural organization elsewhere, not restoration of the original node.
- The no_closure condition produces almost no new nodes or tissue links. In this model, triadic closure is important for new node formation after the intervention.
- Frozen preserves surviving pre-existing structure but cannot create replacement structure.
- The target-site rebuild criterion was not reached in any condition. The original target's vertex set was not reconstituted as an emergent node by the defined Jaccard threshold.
- The model suggests a distinction between persistence, repair, and regeneration: surviving nodes persist; damaged structure may be replaced by new nodes elsewhere; exact local reconstruction was not observed.

## Limitations
- This is a hand-designed graph simulation, not a biological or physical model.
- Triadic closure and reinforcement are explicit mechanisms, so their effects are model-conditional.
- No density-matched endpoint-shuffle control yet; no claim of general emergence is justified.
- Small graph and small node sizes limit generality.
- This experiment is exploratory, not a preregistered confirmatory test.

## Decision
PARTIAL SUPPORT for the narrow proposition that, under continued triadic closure and reinforcement, a damaged network can generate new higher-order nodes elsewhere. No evidence of rebuilding the same target node at its original vertex set under the chosen identity criterion.

## Next validation
Increase network size and pre-damage node size; preregister overlap thresholds; include density-matched endpoint-shuffle and a control with the same number of added edges but no triadic closure. Measure recovery of exact membership, target-site reconstruction, tissue connectivity and robustness.
