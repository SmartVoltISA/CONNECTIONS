# MATCHED TEST — TRIADIC CLOSURE VS RANDOM LINK ADDITION
Date: 2026-12-13
Status: EXECUTED exploratory simulation; 40 seeds per condition; standalone script rerun reproduced summary.

## Question
Does structured two-hop/triadic closure create higher-order organization more effectively than random link accumulation when both conditions receive the same number of accepted link-reinforcement updates?

## Initial network
- 60 vertices; six modules of five vertices, each initialized as a weighted clique (internal edge weight 0.72).
- Sparse inter-module bridges (0.32) and weak background links (0.24).
- The first module is damaged: all its internal links are removed, while external links are preserved.
- Five emergent nodes remain before post-damage growth.
- Emergent node: edge-sharing percolation cluster of triangles with all three edge weights >=0.50.
- Tissue link: at least one cross-link >=0.20 between two emergent nodes.

## Matched post-damage conditions
- 1,800 interaction updates per run; 40 seeds per condition.
- Each update reinforces exactly one eligible pair by +0.22 (cap 1.5); all weights decay by 0.99995.
- Closure: select a two-hop wedge i-k-j and reinforce endpoint pair i-j if its weight is below 0.50; fallback to a uniformly sampled eligible pair.
- Random: select uniformly from all eligible pairs with weight below 0.50.
- Both conditions receive exactly 1,800 accepted reinforcement updates. Final unique strong-edge density is not forced equal.

## Results at update 1,800 (mean over 40 seeds)
Closure: 1.075 nodes; 84.75% coverage; 0.025 inter-node tissue links; 362.5 strong links; edge density 0.2048; largest node 84.375% of vertices; mean node size 48.99; 1.075 new-location nodes; zero target-site rebuilds at Jaccard >=0.50.

Random: 6.150 nodes; 80.125% coverage; 18.775 inter-node tissue links; 206.275 strong links; edge density 0.1165; largest node 56.458% of vertices; mean node size 12.01; 4.975 new-location nodes; zero target-site rebuilds at Jaccard >=0.50.

## Interpretation
Equal interaction-update budgets produce markedly different organization. Two-hop closure produces dense, highly integrated organization; triangles percolate into one giant node. It does not maximize separate node count or inter-node tissue links. Uniform random addition produces more distinct emergent nodes and inter-node links, but lower strong-edge density and a smaller largest-node fraction. In this parameter regime, closure favors integration/coalescence; random addition favors a more fragmented multi-node organization.

## Critical caveat
This is interaction-budget matched, not final-density matched. Final unique strong-edge counts differ because pair selection affects repeated reinforcement and threshold crossing. Differences cannot yet be attributed to topology independently of density.

## Decision
PARTIAL SUPPORT for the claim that connection geometry matters beyond the number of interaction updates. The two selection rules create different structures under equal update budgets. Closure is not universally better: it favors giant integration, while random linking yields more separate nodes and inter-node links.

## Next validation
Run a stricter density-matched test: compare conditions at equal strong-edge counts/densities, then compare node count, largest-node fraction, tissue connectivity, modularity and target recovery. Sweep closure probability and damage severity.
