# DYNAMIC CAPACITY: MEMORY ANCHOR OR RIGIDITY?
Date: 2026-12-13
Status: EXECUTED LOCALLY / SCRIPT AND AGGREGATES STORED

## Question
When the environment changes and a previously used corridor becomes unavailable, does reciprocal memory help agents adapt or trap them in an obsolete route assignment?

## Model and intervention
- 11x11 four-neighbour grid, barrier at column 5.
- Five passages initially open: rows [1,3,5,7,9].
- Start (5,0), goal (5,10).
- Reciprocal memory: each agent stores and penalizes the other agent's used edges.
- Edge cost: 1 + 0.6 * ln(1 + remembered_load(edge)).
- Memory decay tested at 0.85, 0.94, 0.99.
- Pre-change: 80 episodes, noise scale 0.18.
- At the change point, determine agent A's current preferred passage under frozen memory, then close that passage.
- Post-change: 60 episodes; noise scale 0.18 for the first 20 episodes, then zero for the remaining 40.
- Both agents continue using identical rules and simultaneous memory updates.

## Conditions
1. Carry memory through the environment change (decay 0.85, 0.94, 0.99; 100 seeds each).
2. Reset both memories at the change point but continue reciprocal competition (100 seeds).
3. Disable memory after the change and use deterministic zero-noise route choice (100 seeds).

Total: 500 condition-seed runs.

A stable distinct assignment is defined as both agents using a constant but different passage rows for 10 consecutive episodes. Adaptation time is the first episode of the first such 10-episode interval.

## Results

| Condition | Stable distinct assignment in final 10 episodes | Mean first stable episode | Mean route distance in final 20 episodes |
|---|---:|---:|---:|
| Carry memory, decay 0.85 | 100/100 | 2.29 | 1.0000 |
| Carry memory, decay 0.94 | 100/100 | 2.90 | 1.0000 |
| Carry memory, decay 0.99 | 99/100 | 3.73 | 1.0000 |
| Reset memory, continue competition | 100/100 | 6.46 | 0.9999 |
| Disable memory after change | 0/100 | Not reached | 0.0000 |

For the carry-memory conditions, the final 20-episode route distance was 1.0 in every run. With decay 0.99, 99/100 runs met the stricter constant-passage criterion over the final 10 episodes, although all 100 had distinct passages at the final observation.

## Interpretation
1. The old memory does not trap the agents in the closed corridor; the closed edges become unavailable, and both agents find alternatives.
2. Carrying memory accelerates stable re-assignment compared with clearing memory at the change point: mean 2.29–3.73 episodes versus 6.46.
3. Clearing memory does not prevent differentiation if reciprocal competition and symmetry-breaking noise remain active.
4. Disabling memory and interaction after the change causes the two deterministic agents to choose the same route.
5. In this model, memory is both an anchor and a source of path dependence. It speeds adaptation when it preserves useful relational history, but this test does not establish that memory is always beneficial.

## Decision
SUPPORTED WITH STRICT SCOPE:
Reciprocal memory supports rapid reorganization after a corridor closure in this five-passage graph. In this model, carrying the interaction history accelerates the formation of a new differentiated route assignment.

Not established:
- general adaptive intelligence;
- universal self-organization;
- real-world memory or cognition;
- optimality of the resulting routes.

## Next falsifiable test
Reopen the previously closed passage after a stable new assignment forms. Measure whether agents return to their earlier routes, remain in the new arrangement, or oscillate. This will test hysteresis: whether the path of environmental change affects the system's later state even after the original conditions return.
