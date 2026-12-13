# HIERARCHICAL TISSUE — ISOLATION, CASCADE AND REPAIR TEST
Date: 2026-12-13
Status: EXECUTED exploratory graph simulation; 20 seeds per condition.

## Question
Does the tissue provide alternate paths that preserve nodes, and can local nodes support the tissue? What changes after node removal, node isolation, or partial tissue damage?

## Model
30 elementary vertices; weighted undirected links; link decay 0.9998 per step; reinforcement +0.22 capped at 1.5; baseline link probability 0.14; triadic-closure candidate selection probability 0.70; within-node reinforcement bonus +0.18; cross-node reinforcement bonus +0.10.
An emergent node is a percolating cluster of triangles whose three edges each have weight >= 0.50; triangles join when they share an edge.
A tissue link exists when a cross-link >= 0.20 connects two emergent node sets.
3000 steps; damage at step 1800; metrics every 100 steps.

## Interventions
1. sham: no structural damage.
2. remove_internal_keep_external: remove one strongest internal edge in the largest node while preserving external links.
3. isolate_node: preserve the largest node's internal links but remove links from its vertices to all outside vertices.
4. cascade_node: remove all links touching the largest node's vertices.
5. damage_tissue_25pct: remove 25% of links at or above the tissue-link threshold.

## Post-damage policies
- adaptive: original link formation and decay continue.
- no_new_links_decay: new links are disabled, but decay continues.
- frozen: both new link formation and decay are disabled after damage.
20 seeds per combination, 5 interventions × 3 policies.

## Final means at step 3000
Adaptive:
- sham: 3.10 nodes; 42.0% element coverage; 2.00 tissue links; 29.30 strong micro-links.
- remove internal edge, keep external links: 3.25 nodes; 42.5% coverage; 2.40 tissue links; 29.85 strong micro-links.
- isolate node: 3.20 nodes; 40.3% coverage; 2.50 tissue links; 26.75 strong micro-links.
- cascade node: 2.80 nodes; 34.2% coverage; 2.25 tissue links; 24.05 strong micro-links.
- damage 25% tissue links: 3.05 nodes; 41.8% coverage; 2.25 tissue links; 27.05 strong micro-links.

Frozen control:
- No new links and no decay after intervention. The network remains at its post-intervention state; no repair process is available.
- In sham, old-node identity Jaccard remains 1.0 by construction.
- For structural interventions, frozen retains only the structure that survived the intervention.

No-new-links-with-decay control:
- New links are disabled while decay continues. Existing links eventually fall below thresholds; by step 3000 mean node count is close to zero across conditions. This follows from the specified decay rule.

## Interpretation
Adaptive runs regenerate higher-order structures after damage, whereas frozen runs cannot form replacement links.
Removing one internal edge while preserving external links is often compensated by continued interactions; final node count can equal or exceed sham. This is reorganization, not proof the same node was restored.
Isolation preserves more of the original node identity than cascade removal, because internal structure survives while connectivity to the wider tissue is cut.
Cascade removal causes the strongest loss of element coverage among adaptive damage cases.
The 25% tissue-link deletion is partially compensated by new link formation, but final tissue connectivity remains below sham.
Node identity Jaccard is a structural overlap score, not a semantic identity measure.

## Caveats
This graph model has a hand-designed learning rule; adaptation is possible because new links are explicitly allowed. Frozen control is static by definition. No-new-links-with-decay predictably loses weighted links through decay. The node definition is operational, not universal. Results are exploratory and do not establish biological or physical claims.

## Decision
PARTIAL SUPPORT for a narrow network claim: continued local link formation can compensate for some structural damage and produce replacement higher-order nodes. Existing internal structure can survive isolation, but connectivity to the wider tissue is lost. Complete node cascade damage is harder to compensate.

## Next test
Freeze definitions, then sweep network size, decay, closure probability, and damage severity. Add a density-matched endpoint-shuffle negative control to distinguish structured repair from mere link accumulation. Track node count and exact node membership.
