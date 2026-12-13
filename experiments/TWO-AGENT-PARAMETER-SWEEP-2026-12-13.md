# PARAMETER SWEEP — TWO-AGENT ADAPTATION — 2026-12-13

**Status:** PRELIMINARY ROBUSTNESS CHECK

A compact sweep tested 36 combinations:
- shared attraction for A: −0.65, 0, +0.65;
- shared avoidance for B: −1, 0, +1;
- reinforcement: 0, 0.35;
- trace decay: 0.85, 0.94;
- 5 seeds × 20 episodes per combination;
- each coupled run was paired by seed with an uncoupled run.

## Result

- 6/36 combinations increased the number of unique edges visited and reduced final route overlap.
- 20/36 combinations showed no change in both metrics.
- 10/36 were mixed or contrary.
- The original parameter set (+0.65 attraction, +1 avoidance, 0.35 reinforcement, 0.94 decay) was positive in this small sweep: +15.2 unique edges and −0.985 final overlap versus uncoupled.
- With reinforcement set to zero, coupling produced no expansion in unique edges in this sweep.

## Interpretation

The effect is **parameter-dependent**, not universal. The selected model can produce route differentiation, but the result does not survive all sign and coefficient changes. This is an important limitation, not a reason to hide the result.

The sweep is small (5 seeds per cell) and should be treated as screening, not statistical confirmation. A larger preregistered sweep around the positive region is required.

Full 36-row data: `two_agent_parameter_sweep_2026-12-13.csv`.

The model still uses a fixed graph and hand-designed agent policies. It does not demonstrate creation of new physical connections or explain light/matter.
