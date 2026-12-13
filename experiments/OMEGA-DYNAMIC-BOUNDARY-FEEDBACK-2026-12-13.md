# Ω DYNAMIC BOUNDARY FEEDBACK — 2026-12-13

## Status
EXECUTED / PHENOMENOLOGICAL TOY MODEL

## Question
When mass inflow is held constant, how do spin and external coupling affect a dynamic boundary radius, permeability, plasma proxy, and emergent center proxy?

## Preregistered comparisons
Five base regimes:
- low spin / weak coupling: a0=0.10, coupling=0.25
- high spin / weak coupling: a0=0.90, coupling=0.25
- low spin / strong coupling: a0=0.10, coupling=1.0
- high spin / strong coupling: a0=0.90, coupling=1.0
- high spin / very strong coupling: a0=0.90, coupling=2.0

Two additional recovery controls:
- high spin / strong coupling with an external spin-up term activated after t=100
- same initial conditions without that term

All runs: mdot=0.02, duration=200 dimensionless units, dt=0.02.

## State and update rules
- Accretion output proxy: L_acc=(0.057+0.12a)*mdot.
- Spin extraction proxy: L_spin=min(coupling*0.012*a^2*P, 0.29*M*a^2/dt).
- Outflow proxy: 0.65*L_spin+0.15*L_acc.
- Plasma proxy responds to inflow and outflow and decays at rate 0.7.
- Boundary target: clip(0.62+0.9*plasma+0.8*(outflow-0.5*mdot), 0.35, 1.8).
- Permeability target: clip(0.25+0.35*plasma+0.55*coupling*a^2, 0.08, 0.95).
- Boundary and permeability relax toward their targets.
- Spin receives a small accretion torque proxy and loses spin through extraction.
- Center proxy relaxes toward a weighted function of outflow and permeability.

These equations are phenomenological choices, not derived from general relativity or relativistic magnetohydrodynamics.

## Results
At the same mdot:
- high spin / weak coupling mean total output = 0.00412; low spin / weak coupling = 0.00154 (about 2.68x).
- high spin / strong coupling mean total output = 0.00696; low spin / strong coupling = 0.00161 (about 4.32x).
- high spin / very strong coupling mean total output = 0.00855.
- Spin-channel fraction of modeled output: 57.6% for high spin / strong coupling and 70.0% for high spin / very strong coupling.
- Final boundary radius proxy ranged from 0.6338 to 0.6444 across the five base regimes.
- Final permeability proxy ranged from 0.2646 to 0.5418 across the five base regimes.
- In the high-spin/strong-coupling case, final spin proxy was 0.6921; with the added post-t=100 spin-up term it was 0.7347. The boundary radius proxy changed from 0.6439 to 0.6455 and permeability from 0.5268 to 0.5583.

## Interpretation
Within this constructed model, stronger spin and coupling increase the modeled output and permeability. The boundary radius changes dynamically but its final value is comparatively similar across regimes; permeability is more sensitive. The spin-up recovery intervention produces a modest recovery in spin and permeability, not a dramatic structural reset.

This does not establish a physical black-hole boundary law. In real black holes the event horizon is set by spacetime geometry and mass/angular momentum; plasma pressure or a phenomenological permeability is not the event horizon.

## Limitations
- Dimensionless scalar toy model, not Kerr/GR or GRMHD.
- No true event horizon, magnetic topology, radiation transfer, relativistic jets, or quantum information.
- Center is a proxy, not a derived physical center.
- Boundary radius and permeability are phenomenological state variables.
- Recovery term is an imposed external torque proxy.

## Decision
Keep spin, boundary radius, permeability, plasma state, and center as separate coupled variables in Ω. Do not claim a physical transition from these results. Next test sensitivity to feedback gains and lag, and compare against a fixed-boundary control.

## Reproduction
Run `python omega_boundary_feedback_2026-12-13.py`.
