# HYSTERESIS: MEMORY HISTORY AFTER CORRIDOR REOPENING
Date: 2026-12-13
Status: EXECUTED LOCALLY / SCRIPT AND AGGREGATES STORED

## Question
After agents establish different routes, one corridor is closed and later reopened. Do they return to their original route assignment, or does the intervening history leave a different stable state?

## Model
- 11x11 four-neighbour grid; barrier at column 5.
- Five passages initially open: rows [1,3,5,7,9].
- Start (5,0), goal (5,10).
- Reciprocal memory: each agent stores and penalizes the other agent's used edges.
- Edge cost: 1 + 0.6 * ln(1 + other-agent memory).
- Pre-change phase: 80 noisy episodes (Gamma scale 0.18).
- Closure phase: close the passage used by agent A; 60 episodes, noise for first 20 then zero.
- Reopening phase: restore the closed passage; 60 episodes, noise for first 20 then zero.
- Compare carrying memory through reopening against clearing both memories at reopening while keeping the reciprocal interaction active.
- Decay values: 0.85, 0.94, 0.99; 100 paired seeds per condition.

Total: 3 decay values x 2 memory conditions x 100 seeds = 600 runs.

## Metrics
- Original assignment restored: final agent-specific passage pair after reopening exactly matches the pair before closure.
- Stable distinct assignment: both agents use a constant but different passage for the final 10 episodes after reopening.
- Paired restoration gain: restoration rate with memory carried minus restoration rate after memory reset, using the same seed indices.

## Results

| Decay | Carry memory: original pair restored | Reset memory: original pair restored | Paired gain | Stable distinct after reopening |
|---|---:|---:|---:|---:|
| 0.85 | 79/100 | 25/100 | +54 percentage points | 100/100 in both |
| 0.94 | 90/100 | 29/100 | +61 percentage points | 100/100 in both |
| 0.99 | 87/100 | 23/100 | +64 percentage points | 100/100 carry; 98/100 reset |

## Interpretation
1. The system generally returns to its original agent-specific route assignment when memory is carried through closure and reopening.
2. When memory is cleared at reopening, the agents still form a stable differentiated assignment, but it is much less likely to be the original one.
3. This is path dependence: the final arrangement depends not only on the currently open corridors but also on the sequence of previous states.
4. In this model, memory behaves like a hysteresis-bearing anchor. It preserves the relational history that biases the system toward a previous configuration.
5. The result is not simply route persistence: the original corridor was physically unavailable during the closure phase, yet the original assignment often reappeared after reopening.

## Decision
SUPPORTED WITH STRICT SCOPE:
Reciprocal memory creates measurable hysteresis in this route-choice model. Carrying memory through an environmental cycle makes the original agent-specific route assignment substantially more likely to return than resetting memory.

Not established:
- a universal physical hysteresis law;
- biological memory mechanisms;
- cognition or consciousness;
- general adaptation in arbitrary graphs.

## Next falsifiable test
Vary the duration of the closure and the memory-decay rate independently. Determine whether there is a critical closure duration after which the old assignment is no longer recovered, and whether that threshold shifts predictably with memory decay.
