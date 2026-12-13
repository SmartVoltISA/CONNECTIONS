# Hierarchical tissue damage and recovery test
Date: 2026-12-13
Status: EXECUTED; standalone script rerun locally with matching summary output.

## Question
After links organize into higher-order nodes and nodes into a tissue, can the system recover after damage to an internal link, a whole node, a tissue bridge, or 25% of tissue-level links?

## Model
30 elementary vertices; 3000 steps; 10 seeds per condition. Link weights decay by factor 0.9998 per step. Accepted interactions reinforce a pair by 0.22 (cap 1.5). Baseline interaction probability 0.14. Triadic closure is selected with probability 0.70; within-node reinforcement adds 0.18 and cross-node feedback adds 0.10. Nodes are detected by 3-clique percolation: triangles whose three edges have weight >=0.50, joined when sharing an edge. Tissue edges are cross-node links >=0.20.

## Intervention
At step 1800:
- sham: no deliberate damage;
- remove_one_internal_link: delete the strongest qualifying internal edge in an available node;
- remove_one_node: delete all internal links of the largest available node;
- remove_tissue_bridge: delete the strongest qualifying cross-node link;
- damage_tissue_25pct: randomly delete 25% of links with weight >=0.20.

The ordinary stochastic update process continues after damage. No dedicated repair controller is introduced.

## Mean outcomes at step 3000 (10 seeds)
| Condition | Nodes | Node coverage | Tissue edges | Strong micro-links |
|---|---:|---:|---:|---:|
| sham | 3.6 | 0.517 | 4.8 | 42.3 |
| remove one internal link | 2.7 | 0.410 | 2.5 | 36.5 |
| remove one node | 2.4 | 0.390 | 1.9 | 37.7 |
| remove one tissue bridge | 3.1 | 0.517 | 3.6 | 40.9 |
| damage 25% of tissue links | 2.5 | 0.393 | 1.9 | 34.2 |

## Dynamics
At step 1700 all conditions share the same pre-intervention mean: 2.8 nodes, 0.337 node coverage, 2.3 tissue edges, 23.2 strong links. The intervention occurs at step 1800. The standalone script was rerun locally; its summary matched the recorded values above.
By step 3000 damaged conditions show partial rebound in several metrics, but none matches sham across all measures. Damage to 25% of tissue links causes the largest immediate fall in node coverage and tissue edges, followed by partial recovery.

## Interpretation
The model exhibits partial self-reorganization after perturbation. It does not establish full restoration or an autonomous repair mechanism. Recovery comes from continuation of the same stochastic link-formation rules; there is no dedicated repair controller.
Removing one bridge is less damaging than removing a node or many tissue links in this particular graph and detector. Removing a node does not remove its vertices from the system; it removes their internal strong links, allowing later interactions to reorganize them.

## Limitations
Abstract hand-designed graph model, not biological tissue or physical matter. Only 10 seeds per condition and one intervention time. Node count and coverage are operational graph metrics, not functional performance. Newly formed nodes may replace rather than restore the identity of damaged nodes. No formal preregistration or independent parameter validation was performed.

## Decision
PARTIAL SUPPORT for resilience/reorganization in this toy model. The network rebuilds some higher-order structure after damage, but recovery is incomplete relative to sham. Do not claim that tissue fully protects nodes or that nodes fully maintain tissue.

## Next validation
Freeze the parameter set and use more seeds; track node identity to distinguish restoration from replacement; add a no-reinforcement post-damage control to test whether recovery depends on ongoing learning.
