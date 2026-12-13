# DYNAMIC BOUNDARY AND EMERGENT CENTER — 2026-12-13

## Status
EXECUTED / SYNTHETIC TOY MODEL

This is a minimal two-stream model. It is not a physical simulation and does not establish a universal law.

## Preregistered question
Does allowing the boundary radius and its permeability to adapt change the geometry of two interacting opposing streams, compared with a fixed boundary?

## Hypothesis
A dynamic boundary will track changes in net inflow/loss. A dynamic permeability may further alter separation and movement of the weighted interaction center.

## Null hypothesis
Boundary adaptation does not produce measurable differences from the fixed-boundary control.

## Model
- Two opposing streams have positions x+ and x-.
- Each stream has a changing mass.
- The center is emergent: C = (m+ x+ + m- x-) / (m+ + m-). It is not assigned a fixed coordinate.
- Boundary radius R limits displacement outside the boundary.
- Permeability P scales stream drive and interaction coupling.
- Three phases, each 120 steps: net inflow, balanced exchange, net losses.
- Stream input bias changes from +0.35 to 0 to -0.35 across phases.
- 300 seeds per mode; 360 steps per run.

## Compared modes
1. Fixed: R=0.8 and P=0.55.
2. Dynamic radius: R adapts to net inflow/loss and weighted spread; P remains 0.55.
3. Dynamic radius and permeability: both R and P adapt using spread and net flow.

## Aggregate results (300 runs per mode)
- All runs remained numerically bounded under the declared separation<3 criterion.
- Mean separation during net inflow: fixed 1.0518; dynamic R 1.2312; dynamic R+P 1.2531.
- Mean separation during balanced exchange: fixed 0.0269; dynamic R 0.0315; dynamic R+P 0.0159.
- Mean separation during net losses: fixed 1.0071; dynamic R 0.8586; dynamic R+P 0.8897.
- Mean absolute center shift from inflow to balanced phase: fixed 0.2922; dynamic R 0.2515; dynamic R+P 0.3722.
- Mean absolute center shift from balanced to loss phase: fixed 1.9284; dynamic R 2.0191; dynamic R+P 2.4718.
- Final mean boundary radius: dynamic R 0.6509; dynamic R+P 0.6587; fixed 0.8.
- Final mean permeability: fixed/dynamic R 0.55; dynamic R+P 0.6710.

## Interpretation
The center moves because it is calculated from changing stream masses and positions, not pinned to an origin. The boundary also changes in adaptive modes. The adaptive boundary does not simply stabilize the system: it changes the response differently in each phase. In this model, dynamic permeability increases center displacement during the final phase and slightly reduces separation in the balanced phase.

The experiment does not show that one mode is universally better. The outcome depends on update equations, gains, phase schedule, and initial conditions.

## Limitations
- One-dimensional two-stream abstraction; no full 3D helix.
- Boundary is represented by a scalar radius, not a deformable surface.
- Permeability is a scalar.
- Center is a weighted centroid; alternative center definitions may produce different results.
- No proof of real-world physical correspondence.

## Decision
Retain the dynamic boundary as an independent state variable. Do not freeze the center or assume boundary adaptation necessarily stabilizes the system. Next test: asymmetric perturbations, boundary lag, and parameter sweeps, with center definitions preregistered.

## Reproduction
Run `python dynamic_boundary_center_2026-12-13.py`.
