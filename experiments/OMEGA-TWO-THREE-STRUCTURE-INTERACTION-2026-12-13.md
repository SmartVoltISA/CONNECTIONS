# Ω TWO-/THREE-STRUCTURE INTERACTION TEST — 2026-12-13

## Status
EXECUTED / EXPLORATORY REACTION-DIFFUSION TOY MODEL.

## Question
Can two or three initially localized perturbations remain distinct, merge, or split under coupled field dynamics and counter-rotating transport?

## Parameter selection
A preliminary grid over Gray–Scott feed/kill parameters identified F=0.05, k=0.065 as a regime where two initial perturbations did not proliferate into dozens of small spots. This is exploratory parameter selection, not an independent confirmatory test.

## Model
Two fields u and v on a periodic 64×64 grid:
- du/dt = 0.16∇²u - u v² + F(1-u) - div(u w)
- dv/dt = 0.08∇²v + u v² - (F+k)v - div(v w)
- F=0.05, k=0.065, dt=1, 4000 steps.

Counter-rotating transport:
- w = omega * tanh((v-mean(v))/(0.10*mean(v)+epsilon)) * J(grad(v))/(1+|grad(v)|)
- Direction reverses across the concentration layer.
- This is an imposed phenomenological transport term, not a derived plasma or gravitational flow.

Initial conditions:
- Each seed is a 5×5 patch with v=0.28 and u=0.88.
- Two-seed line: (23,32), (41,32).
- Three-seed line: (16,32), (32,32), (48,32).
- Three-seed amplitude controls: middle seed 0.20, 0.28, or 0.35; outer seeds 0.28.

## Detection rule
A connected component of v > mean(v)+0.06 is counted if it contains at least 5 cells.
This counts connected high-concentration structures, not necessarily point-like centers. Field images must be inspected alongside the scalar count.

## Results
Two-seed line:
- omega=0.00: 2 connected structures at final time.
- omega=0.08: 2 structures.
- omega=0.16: 2 structures.
- omega=0.30: 5 structures, indicating deformation/splitting in this detector.
- At omega≤0.16 the two structures persist as elongated bands/filaments, not compact point centers.
- Their measured centroids remain near their original x positions; modest transverse displacement appears under rotation.

Three-seed line:
- Equal initial amplitudes: 3 elongated structures remain.
- Weaker middle seed (0.20): still 3.
- Stronger middle seed (0.35): still 3.
- Tested amplitude differences did not produce winner-take-all competition.

## Important correction
The final images show extended bands/filaments, not isolated point-like centers. It would be incorrect to claim this experiment demonstrated two or three compact centers, pairwise attraction, merger, or a common central attractor. The operational component counter is a structure counter.

## Interpretation
Within this Gray–Scott parameter regime, two or three separated elongated structures can persist under weak-to-moderate counter-rotating transport. Stronger transport (omega=0.30) deforms and splits the structures. The tested amplitude imbalance does not eliminate a weaker neighboring structure.

## Not established
- No confirmed point-center formation, attraction, orbiting, merger, or competitive exclusion.
- No astrophysical, plasma, gravitational, or relativistic inference.
- The reaction-diffusion model is not mass/energy conserving in the astrophysical sense.
- Periodic boundaries and the contrast-based component detector affect observed patterns.
- Parameter selection was exploratory; independent preregistered validation remains necessary.

## Decision
Do not mark the center-formation hypothesis as confirmed. Record a narrower result: persistent multi-filament structures and a transport-dependent splitting transition were observed in this toy model.

## Next experiment
Change the field dynamics so localized peaks are stable rather than expanding into bands; preregister a compact-peak detector based on peak prominence, width, and basin separation. Then test whether two peaks approach, orbit, merge, or compete. Keep this experiment as a negative/partial result.
