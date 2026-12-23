# RLT-BH-001B registration

Committed before any run on the 001B seeds (label `RLT-BH-001B`). Exploration used only 001A seeds;
its scripts and output are in `evidence/exploratory/`. The hypotheses below were formed there.

## Definitions

- G(p,q;θ) = exp(iθ p·σ⊗q·σ) for unit vectors p, q. At θ = π/4 it is in the CNOT class.
- A dressed gate is (u⊗v)·G. In the brickwork, any dressing can be moved into this form.
- **κ, successive-axis overlap** = ½[(R(v)q·p)² + (R(u)p·q)²], with R(u) the rotation of u.
  κ = 0: successive generators on a shared qubit anticommute once the dressing is carried along.
  κ = 1: they commute. For an undressed gate κ = (p·q)².
- S is the half-cut entropy (nats) of n qubits, averaged over seeds, at depth n unless stated.
- "Published" sampling is the paper's Cayley rule. "Isotropic μ" is a normalised Gaussian quaternion with
  mean μ on the real part. μ = 0 is Haar.
- The unit of analysis is the gate. Every gate gets its own disjoint batch of 64 seeds.
  Intervals are 99% Welch intervals.

## Hypotheses and decision rules

| Id | Question | Rule |
|---|---|---|
| H1 | Is the 001A effect real on fresh seeds and other sizes? Groups A (YBE holds, κ = 0) and C (YBE broken, κ = 1), 24 gates each, n = 6, 8, 10, 12, 14, published sampling | CONFIRMED if A − C > 0 with its interval above 0 at every n |
| H1c | Haar control at the same sizes | VALID if the interval lies within ±10% of the published gap at every n |
| H2 | Does the YBE matter once κ is fixed? Group B: dressed gates with κ = 0 and YBE residual above 1 | YBE ADDS NOTHING if (A − B)/(A − C) has its interval inside ±0.10 at every n. YBE MATTERS if the interval is above 0.10 at any n. Otherwise INCONCLUSIVE |
| H3 | Is the YBE needed for the effect? Undressed gates at θ = 0.15π, 0.20π, 0.30π, where the YBE fails for every p, q; n = 10 | NOT NEEDED if the κ = 0 minus κ = 1 gap is above 0 at all three angles |
| H4 | Which quantity predicts S? 150 random dressed gates, n = 10 | κ IS THE PREDICTOR if R² with κ alone is at least 0.90 and adding the YBE residual raises it by less than 0.02 |
| H5 | Does the effect depend on sampling? Isotropic μ = 0, 0.5, 1, 1.5, 2, 3; n = 10; A − C gap | CONDITIONAL if the gap at μ = 0 is within ±10% of the largest gap and the gaps for μ ≤ 2 increase in order. No prediction for μ = 3, where scrambling itself weakens |
| H6 | iSWAP class: 40 conjugates (u⊗u)·iSWAP·(u⊗u)† (YBE holds) against 40 dressings (u⊗v)·iSWAP (YBE broken); depth 4; n = 8, 10, 12 | Two-sided. Report FASTER, SLOWER or INCONCLUSIVE at each n |
| H7 | Named Clifford controls, 1024 paired seeds, n = 10: R, bare CNOT, locally dressed CNOT, CZ, Z⊗X and Z⊗Z generators, iSWAP, SWAP, identity | Prediction from κ: R, CNOT, dressed CNOT and Z⊗X lie within ±10% of the A − C gap of each other; CZ and Z⊗Z lie at least half the gap lower; SWAP and identity give 0 |
| H8 | Does the YBE imply κ = 0 in the CNOT class? 300 random starts of a solver for the braid equation over all two-sided dressings | SUPPORTED if every solution (residual < 1e-8) has κ < 1e-6. This is numerical evidence, not a proof |
| A5 | Corrected gate-error rule. 2048 fresh paired seeds, errors 0.01, 0.03, 0.1 rad, margin 2% of the CNOT infidelity, 95% intervals of YB − CNOT | ADVANTAGE if the upper limit is below 0. NO ADVANTAGE if the lower limit is above −margin. INCONCLUSIVE otherwise |

If both ADVANTAGE and NO ADVANTAGE conditions hold (a real but negligible gain), report NEGLIGIBLE.

## Integrity controls (B1)

- Axiom audit must reject: a theorem using `axiom hidden : False`; names that contain an allowed name
  (`Fake.propext`, `propext2`); `sorry`; `native_decide`; a missing theorem; an allowed axiom that is not registered for that theorem.
- The 001A audit is run on the same inputs, to reproduce defect K1.
- A5 rule must give ADVANTAGE, NO ADVANTAGE, INCONCLUSIVE and NEGLIGIBLE on four synthetic inputs built for each.
- OxiLean and Nanoda must accept the exports of the 20 upstream theorems, the 001A file and the 001B file, and must reject
  an export whose theorem statement has been swapped. Nanoda must refuse an export with an unlisted axiom.
