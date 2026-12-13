# Ω DYNAMIC BOUNDARY HYSTERESIS — 2026-12-13

## Status
EXECUTED / PHENOMENOLOGICAL TOY MODEL

## Research question
Does the dynamic boundary retain path dependence when spin is reduced and restored? Which state variable carries the lag: plasma, radius, or permeability?

## Preregistered cycle
At fixed mass inflow mdot=0.02, impose four 100-unit phases:
1. high spin target 0.90;
2. depleted target 0.25;
3. restored target 0.90;
4. depleted again target 0.25.

Compare three variants:
- baseline: slow plasma, radius, and permeability relaxation;
- fast boundary/plasma: fast radius and plasma relaxation, slow permeability;
- fast all-state: fast radius, plasma, and permeability relaxation.

## Measurement
For the first depletion branch and the subsequent restoration branch, compare R and P at matched observed spin bins (19 matched bins). Report mean absolute difference between branch means.

## Results
- Baseline: mean |ΔR|=0.00735; mean |ΔP|=0.09298.
- Fast boundary + plasma: mean |ΔR|=0.000589; mean |ΔP|=0.09175.
- Fast all-state relaxation: mean |ΔR|=0.000316; mean |ΔP|=0.01689.

## Interpretation
In this constructed model, most of the radius loop disappears when plasma and boundary relax quickly. Most of the permeability loop remains until permeability itself is also allowed to relax quickly. This is consistent with separate state-dependent lag in plasma/radius and permeability.

The result demonstrates path dependence created by the chosen update equations. It does not establish hysteresis in an astrophysical event horizon or real black-hole magnetosphere.

## Limitations
- Dimensionless phenomenological model, not general relativity or relativistic magnetohydrodynamics.
- Spin target is externally controlled; it is not a self-consistent black-hole spin evolution.
- Radius and permeability are abstract state variables, not physical horizon observables.
- No statistical uncertainty: this is a deterministic controlled trajectory, not a stochastic ensemble.
- Matched-bin branch differences depend on chosen phase schedule and binning.

## Decision
Keep plasma, boundary radius, and permeability as separate dynamic state variables. Do not collapse them into a single boundary parameter. Next test: remove externally imposed spin target and close the loop with a physically constrained spin-energy reservoir; then test multiple cycles and perturbations.

## Reproduction
Run `python omega_boundary_hysteresis_2026-12-13.py`.
