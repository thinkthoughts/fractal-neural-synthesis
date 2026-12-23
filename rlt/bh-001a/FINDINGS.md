# RLT-BH-001A findings

Status: developer evidence candidate. Independent acceptance is pending. AI-assisted (Claude), directed by Dan Hawkley.

## Answer to the priority question

**On these tests, the procedural Yang–Baxter (YB) architecture shows no advantage beyond storage
compression and ordinary unitary scrambling.** The reason is structural: R is a CNOT up to
one-qubit rotations, so with one-qubit layers around every gate the two circuits belong to the
same family. One smaller, conditional effect of the Yang–Baxter equation (YBE) did survive testing.
It is the best lead for 001B.

| Rule (fixed before the large runs) | YB | CNOT, same seeds | Result |
|---|---|---|---|
| A1 Half-cut entropy, depth 16, 2048 fresh seeds | – | YB higher by 0.0018 nats [0.0007, 0.0028] | Inside the ±0.005 margin: no advantage |
| A2 Depth to 99% of Page, n = 4, 6, 8, 10, 12 | 4, 9, 12, 14, 16 | 4, 9, 12, 14, 16 | No advantage |
| A3 Unitarity error of the whole circuit (n = 6, 16 seeds): fp16 / fp32 / fp64 | 1.3e-2 / 1.8e-6 / 8.4e-15 | 6.1e-3 / 6.6e-7 / 1.5e-15 | YB worse, all 16 seeds |
| A4 Exact state size, n = 10 | 1.232 MB | 1.222 MB | No saving |
| A5 Infidelity, 0.03 rad gate error | 0.0688 | 0.0683 | YB slightly worse |

In the published 16-seed comparison, the RMSE gap between YB and CNOT is −0.0004 nats with a
bootstrap interval of [−0.0036, 0.0033]. Drawing 16 seeds at random from the 2048 puts YB ahead
61% of the time.

## Confirmed findings

**F1. The published numbers reproduce.** All 1,491 telemetry values match to 1e-9 with the
unmodified script. Separate code gives the same Page-curve R² for both circuits. All 20 Lean
theorems build with the axioms listed in the paper.

**F2. R is a Clifford gate and is locally equivalent to CNOT.** R = exp(iπ/4 Y⊗X). Both facts are
kernel-checked in `lean/RltBh001a.lean` with no axioms. Section 5.2 calls R
"non-Clifford-compatible". For all 16 published seeds, a CNOT circuit with constant extra rotations
gives the same final state to 1e-15.

**F3. The YBE has nothing to act on in the published circuit.** Local layers separate every pair of
R gates that share a qubit, so there are 0 places to apply a braid move. The paper says this breaks
the global braid invariance. Where braid moves do apply (no local layers):
- Random 640-letter braid words give R² = 0.59 against Page, and every entropy is a whole multiple of ln 2.
- The bare R brickwork returns to a product state every 10 layers.
- The braid group image is finite: 8, 48, 384 and 3,840 elements for 2 to 5 strands.

**F4. The YBE is linked to faster scrambling, under one condition.** This is exploratory (Amendments 1–3).
In the family exp(iπ/4 p·σ⊗q·σ), every gate has CNOT's entangling power and the YBE holds exactly when p ⊥ q.

| Local rotations | Rank correlation, YBE residual vs entropy, depth 16 | YBE gates minus p = q gates |
|---|---|---|
| Published Cayley sampling | −0.90 [−0.94, −0.84] | +0.131 nats [0.127, 0.134] |
| Haar sampling from the same 32-byte seed | −0.07 [−0.24, 0.10] | +0.0006 nats [−0.0003, 0.0014] |

Four limits on this result:
- It depends on the Cayley sampling being far from uniform (mean q₀² is 0.71; Haar gives 0.25).
- CNOT's own axes are perpendicular (Z ⊥ X), so it shares the benefit. That is why A1 and A2 show no gap.
  YB does lead CNOT early, by up to 0.15 nats at depth 2, and the lead fades to 0.002 by depth 16.
- It reverses for iSWAP. iSWAP satisfies the YBE and is slower than all 50 YBE-breaking variants tested.
- In this family the YBE is the same condition as "neighbouring gate generators anticommute". These
  tests cannot separate the two, and the iSWAP reversal argues against the YBE as the general cause.

Changing the gate matters more: iSWAP with the same seeds reaches 99% of Page at depth 10 for n = 8, 10 and 12.

**F5. Storage, memory, time and exactness are four different things** (n = 10, depth 16).

| Quantity | Value |
|---|---|
| Seed | 32 B, for any circuit here, including a seeded random state |
| Parameters the seed expands to | 960 B, so 30× expansion |
| Working memory (state vector) | 16,384 B, doubling with each qubit; 16 GiB at n = 30 |
| Dense unitary used for the 524,288× figure | 16,777,216 B, never formed by any arm |
| Exact state | 1.23 MB, 75× the fp64 state |
| fp64 error against the exact state | 6.5e-16 per amplitude |
| R gate vs CNOT as a permutation (n = 20) | about 4× slower |

Exact Cayley products stay exactly unitary through 1,000 steps (the paper checks 50) and grow by about
15 bits per step. In fp16, one renormalisation per step cuts the unitarity error at step 1,000 from
1.15 to 0.0005.

**F6. The published unitarity check is weaker than its description.** It tests the norm of one output
state. A deliberately non-unitary gate passes it (error 1e-14) and fails the full-matrix test (0.53).
The published circuit passes the full test too: 1.5e-14 at n = 10.

**F7. Three statements differ from their Lean theorems.**
- Section 5.2 credits Theorem 13 with an induction over all steps. It covers one step. The claim is true and is now proved for any number of steps (`composed_unitary`).
- Table 5 credits Theorem 17 with norm preservation under U. Its statement contains no U.
- Theorem 14 checks a scalar recurrence giving 9, with no theorem linking it to the 8×8 matrix.

**F8. The Haar row in Table 2 is mislabelled.** The script samples 16 KB random states, not 16.78 MB unitaries.

**F9. The 40-core R² = 0.9822 is not an independent test.** The number reproduces. After t = 0.5 the
model entropy is set to the reference curve plus at most 1.8%. Removing the model's own terms raises
R² to 0.9847, and moving the switch to the true crossing (t = 0.570) gives 1.0000.

## Outstanding gaps

- Independent replay on Dan's VPS.
- 40-core timing (BLOCKED: needs the authors' hardware).
- Exact circuit norm was checked for one published seed. No n-qubit circuit theorem exists in Lean.
- No second kernel (for example nanoda) has checked either Lean file.
- F4 is post hoc and covers n = 10 only.
- The GKP, Raychaudhuri, Niemeier and QPO sections were replayed, not independently derived.
- The repository's BSL licence and its CC-BY `.zenodo.json` disagree. See `LICENSES.md`.

## Process notes

- `PROTOCOL.md` and the commit history show what was fixed before each run. F4 came from amendments.
- The protocol table first said iSWAP breaks the YBE. That was wrong; the correction is in Amendment 1.
- The first p,q experiment (`e5_pq.json`) shared seeds between gates, which made its intervals too narrow. It is kept and is not used. `e6` replaces it.

## Proposed RLT-BH-001B priorities

1. **Explain F4.** Preregister a confirmation on fresh seeds and n = 6–14. Vary the sampling bias continuously. Derive the entropy gain per layer from p·q. Find gate families where the YBE and neighbour anticommutation come apart.
2. **Test the YBE where it can do work.** Use circuits with braid segments between local layers, and measure gate count saved by braid moves against a standard Clifford optimiser.
3. **Extend the Lean layer.** Prove unitarity for whole n-qubit circuits, state the general local-equivalence rewrite, and check both files with a second kernel.
4. **Prepare author questions**, for Dan's decision on when to send: the Clifford wording, Theorems 13, 14 and 17, the Haar row, and the licence.
