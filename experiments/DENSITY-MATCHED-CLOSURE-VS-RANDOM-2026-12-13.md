# DENSITY-MATCHED TEST — TRIADIC CLOSURE VS RANDOM LINKING
Date: 2026-12-13
Status: EXECUTED exploratory simulation; 40 seeds per condition; standalone script rerun reproduced summary.

## Question
Do closure and random linking still produce different higher-order structures when final strong-edge count is held exactly equal?

## Initial condition
Same 60-vertex modular network as the matched interaction-budget experiment: six modules of five vertices, weighted cliques, sparse inter-module bridges and weak background links. Internal strong links of the first module are removed; external links remain. Five emergent nodes are detected before growth. Node = edge-sharing percolation cluster of triangles with all three edge weights >=0.50. Tissue link = any cross-link >=0.20 between two emergent nodes.

## Conditions
- 40 seeds per condition.
- Both conditions stop at exactly 200 strong links (weight >=0.50).
- Closure chooses a two-hop wedge and reinforces its endpoint pair, with random fallback.
- Random chooses uniformly among eligible pairs.
- Each update adds +0.22, capped at 1.5; all weights decay by 0.99995 per update.
- Number of updates is allowed to differ to hold final strong-edge count equal.

## Results at exactly 200 strong links (mean over 40 seeds)
Closure: 1.675 nodes; 78.875% coverage; 0.825 inter-node tissue links; largest node 74.833% of vertices; mean node size 34.92; 1.6 new-location nodes; zero target rebuilds; mean 1,171.3 updates required.

Random: 6.800 nodes; 79.292% coverage; 22.275 inter-node tissue links; largest node 51.625% of vertices; mean node size 9.65; 5.3 new-location nodes; zero target rebuilds; mean 1,767.525 updates required.

## Interpretation
The structural difference remains when final strong-edge count is exactly matched. Closure forms larger, more integrated percolating nodes and reaches the target edge count in fewer updates. Random linking forms more distinct nodes and many more inter-node tissue links. Similar element coverage does not imply similar organization. Neither mechanism reconstructs the original damaged module under the chosen identity criterion.

## Decision
PARTIAL SUPPORT for a topology-dependent organizational trade-off. At equal strong-edge count, closure favors coalescence/integration; random linking favors multiple distinct nodes and links between them. Closure is more efficient at creating threshold-crossing strong edges in this model, but does not maximize modular structure.

## Limitations
The model starts from a deliberately structured modular network; it is not spontaneous matter formation. Node definitions and thresholds are operational. Results are parameter-dependent and exploratory. Jaccard identity is set overlap, not semantic or functional identity. No biological or physical inference follows directly.

## Next validation
Sweep closure probability, initial modularity, module size and damage severity. Measure the transition from many separate nodes to one giant percolating node; test whether an intermediate closure regime maximizes tissue connectivity without collapsing modules.
