# TWO-AGENT ADAPTATION — 2026-12-13

**Repository:** CONNECTIONS  
**Status:** COMPUTATIONAL PILOT / REPRODUCED  
**Scope:** adaptive route selection with private and shared memory.

## Question

Can two agents with different objectives and memory produce differentiated routes through interaction, compared with otherwise equivalent agents that do not share memory?

## Hypothesis

A goal-directed exploiter (A) that prefers reinforced edges and a novelty-seeking explorer (B) that avoids reinforced edges will develop complementary route use when they share a decaying trace of prior activity.

## Null hypothesis

Shared memory does not materially change route differentiation or the range of edges visited relative to the uncoupled control.

## Model

- Fixed 9×9 four-neighbor grid.
- A vertical barrier separates the left and right sides; crossings are available only at rows 1 and 7.
- Both agents travel from (4,0) to (4,8).
- A prefers edges reinforced by shared history.
- B avoids edges reinforced by shared history.
- Both agents retain private edge-use memory.
- Shared and private traces decay by 0.94 per episode.
- Traversal adds 0.35 to the relevant trace.
- 100 deterministic seeds × 60 episodes per condition.

## Controls

1. **Coupled:** private memory plus shared cross-agent trace.
2. **Uncoupled:** private memory only.
3. **No memory:** neither private nor shared memory.
4. **Solo A / Solo B:** single-agent baselines.

## Results

| Metric | Coupled | Uncoupled |
|---|---:|---:|
| Mean route length A | 14.00 | 14.00 |
| Mean route length B | 14.59 | 14.00 |
| Mean unique edges visited across both agents | 119.34 | 94.00 |
| Final route overlap (Jaccard) | 0.062 | 1.000 |
| Final route edge symmetric difference | 26.12 | 0.00 |

Paired seed-level difference (coupled − uncoupled):
- Agent A mean route length: 0.00
- Agent B mean route length: +0.591
- Unique edges visited: +25.34
- Final route overlap: −0.938

The coupled system produced a clear separation of the agents' final routes and visited a broader set of edges. Agent B paid a modest route-length cost while Agent A retained the shortest route length. In the uncoupled condition, both agents ended on the same route.

## Interpretation

**Supported within this toy model:** shared memory combined with asymmetric policies can produce complementary route selection and broaden the set of explored relations.

**Not established:** spontaneous creation of new connections, emergence of a new physical medium, consciousness, light, matter, or a universal law. The graph is fixed; only route costs and agent choices change. The policies and coefficients were designed by us, so the outcome is conditional on those rules.

## Reproducibility

Run:

```bash
python experiments/two_agent_adaptation.py --seeds 100 --episodes 60 --out results
```

The script writes per-seed rows to CSV and an aggregate JSON summary. Repeated runs with the same settings are deterministic.

## Next falsification step

Sweep the shared-attraction, shared-avoidance, reinforcement, and decay coefficients, including zero and sign-reversed controls. Then test whether route differentiation survives when:
- agent order is fixed versus randomized;
- goals are different versus identical;
- memory is private-only, shared-only, or both;
- the graph topology is changed while keeping the policy fixed.

A useful result must survive parameter sweeps and controls, not just the selected configuration.
