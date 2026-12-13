# Ω STABILITY / PARAMETER SWEEP — 2026-12-13

## Status
EXECUTED. 405 parameter combinations completed. Phenomenological toy model, not an astrophysical simulation.

## Source baseline
Equations carried forward from omega_autonomous_feedback_model_2026-12-13.py in this repository. The source and protocol were fetched from GitHub before extending the experiment.

## Frozen sweep grid
- Coupling: 0, 0.1, 0.25, 0.5, 0.8, 1.2, 1.8, 2.5, 3.5 (9 values)
- Mass inflow mdot: 0.005, 0.01, 0.02, 0.04, 0.08 (5 values)
- Initial spin: 0.1, 0.5, 0.9 (3 values)
- Initial environment: baseline; compressed/low-permeability; expanded/high-permeability (3 values)
- Duration 300 dimensionless units; dt=0.05
- Total: 9 × 5 × 3 × 3 = 405 runs.

## Equations
- Lacc=(0.057+0.12a)*mdot
- Lspin=min(coupling*0.010*a²*P, 0.29*M*a²/dt)
- outflow=0.15*Lacc+0.65*Lspin
- plasma update: rho += (0.65*mdot+2.4*outflow-0.55*rho)*dt
- spin update: a += (0.045*mdot*(1-a)-0.45*Lspin/max(M,0.2))*dt
- R target=clip(0.50+0.85*rho+0.30*outflow, 0.25, 1.5)
- P target=clip(0.18+0.45*rho+0.40*coupling*a², 0.05, 0.95)
- R and P relax toward targets with rates 0.035 and 0.055.
- Center is a scalar proxy following flow/permeability imbalance.

## Operational stability criterion
A run is counted as converged only if all values are finite and bounded, and in the final 20%:
- absolute linear trends of spin, R, P and plasma are each <2e-5;
- coefficient of variation for each is <1%.
This finite-window criterion is not a proof of asymptotic stability.

## Results
- 405/405 runs finite.
- 405/405 remained within declared numerical bounds.
- 15/405 met the strict finite-window convergence criterion.
- At mdot=0.02, mean final spin across initial conditions declined with coupling: coupling 0: 0.6078; 0.8: 0.5622; 1.8: 0.4889; 3.5: 0.4003.
- At mdot=0.02, mean final permeability rose: coupling 0: 0.1914; 0.8: 0.3072; 1.8: 0.3799; 3.5: 0.4246.
- At mdot=0.02, mean final boundary radius changed modestly: coupling 0: 0.5217; coupling 3.5: 0.5282.
- Initial-condition spread remains substantial, especially in spin and permeability. The finite horizon does not establish a unique attractor.
- Five representative timestep checks (dt=0.05 vs 0.025) showed final-spin differences from 1.4e-5 to 1.07e-4 and small R/P/plasma differences.

## Interpretation / decision
The sweep supports parameter sensitivity: stronger coupling is associated with lower spin and higher permeability in this model, while R responds weakly. All runs are numerically bounded, but only 15 meet the strict convergence rule. Do not describe the system as universally self-stabilizing or as having a proven stable cycle.

## Limitations
- Coefficients are phenomenological and not fitted to observations.
- No Kerr metric, GR, relativistic MHD, radiative transfer, or quantum information.
- Mass and energy bookkeeping are proxies.
- Only one scalar center exists in this model; it cannot test formation or competition of multiple spatial centers.
- Boundedness is partly enforced by clipping; it is not a physical stability proof.
- Convergence classification depends on the finite horizon and thresholds.

## Next experiment
Build a spatial multi-zone extension with at least 2D plasma density and several candidate centers. Test whether one center dominates, multiple centers coexist, or the system transitions between them. Keep that extension separate from this baseline.
