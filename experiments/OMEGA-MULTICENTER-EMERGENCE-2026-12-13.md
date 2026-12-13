# Ω MULTI-CENTER EMERGENCE — 2026-12-13

## Status
EXECUTED / EXPLORATORY SPATIAL TOY MODEL.

## Research question
Can multiple centers emerge from an initially distributed field without prescribing their final locations? How do initial seeds, reaction parameters, and a counter-rotating transport term affect the resulting pattern?

## Important model transition
An initial chemotaxis-style density/potential prototype relaxed almost completely to a homogeneous field for the tested parameter set. At stronger attraction it became numerically unstable. Its apparent peak counts near zero variance were detector artifacts, so those outputs were rejected and are not used as results.

The executed spatial experiment uses a Gray–Scott reaction-diffusion system because it produces reproducible localized patterns from distributed perturbations. This is a distinct exploratory model, not a continuation of the previous spin/plasma equations.

## Model
Two dimensionless fields:
- u: feed/substrate field
- v: autocatalytic pattern-forming field

Equations:
- du/dt = Du * Laplacian(u) - u*v^2 + F*(1-u) - div(u*w)
- dv/dt = Dv * Laplacian(v) + u*v^2 - (F+k)*v - div(v*w)

Parameters:
- Du = 0.16
- Dv = 0.08
- periodic 96x96 grid
- dt = 1
- 8000 steps
- standard Gray–Scott feed/kill parameters varied by case.

Counter-rotating transport:
- w = omega * tanh((v-mean(v))/(0.10*mean(v)+epsilon)) * J(grad(v))/(1+|grad(v)|)
- The sign reversal across the concentration layer gives opposite local swirl directions in different field layers.
- This term is phenomenological and is not derived from fluid or plasma equations.

## Center definition
A center is counted as a connected component of v > 0.20 with:
- at least 8 grid cells;
- nearby peaks within 4 cells merged by a peak-distance rule.

Center count therefore depends on this explicit operational detector and is not a universal geometric invariant.

## Executed scenarios
1. No-seed control.
2. One initial seed.
3. 24 distributed seeds.
4. Different random seed layout.
5. Alternate Gray–Scott parameter regime F=0.025, k=0.060.
6. Replicating pattern regime F=0.030, k=0.062.
7. Counter-rotation omega=0.08.
8. Stronger counter-rotation omega=0.16.
9. Three additional random-seed robustness runs at seeds 3, 12, 99.

## Results
- No-seed control remained homogeneous and produced 0 detected centers.
- One initial seed produced 20 detected centers by step 8000: pattern replication occurred.
- 24 distributed seeds produced 51 centers.
- Alternate random seed layout produced 54 centers.
- Alternate parameter regimes produced 58 and 67 centers.
- With omega=0.08, final count was 51; with omega=0.16, 54; baseline no-rotation count was 51.
- Three robustness seeds (3, 12, 99) produced 51, 51, 51 centers. A separate six-seed exploratory run produced counts 51–55.
- The center count rose through the run rather than immediately appearing as a fixed set. For the distributed-seed case it rose from 9 at step 250 to about 51 by step 8000.
- Counter-rotation changed the detailed pattern modestly but did not materially change the overall center-forming mechanism.

## Interpretation
The model demonstrates a mathematical mechanism in which localized centers/patterns emerge and replicate from an initially perturbed field without prescribing their final coordinates. The one-seed run is particularly informative: one localized perturbation led to a multi-center pattern.

The dominant mechanism in this model is reaction-diffusion/autocatalysis. Counter-rotating transport is a secondary modifier, not the demonstrated cause of center formation.

## Not established
- No claim about real galaxies, stars, black holes, plasma physics, or general physical law.
- No proof that centers attract, merge, or compete in the same way as astrophysical objects.
- The exploratory two-seed runs proliferated into many spots, so they did not isolate pairwise merger dynamics.
- The model has no relativistic gravity, mass-energy conservation law, Kerr metric, or MHD.
- The center detector threshold affects the reported counts.

## Decision
Keep this as a separate Ω spatial-pattern experiment, not as a validated astrophysical model. It supports the narrower hypothesis that a center can emerge from distributed local interactions. Next experiment: isolate two- and three-center interactions in a parameter regime that suppresses uncontrolled spot replication; then measure approach, separation, merging, and persistence with explicit controls.
