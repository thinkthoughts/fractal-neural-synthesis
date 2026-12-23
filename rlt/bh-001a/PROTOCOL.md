# RLT-BH-001A protocol

Question: does the procedural Yang–Baxter (YB) architecture of Paper 7 v6.0 give a
measurable advantage beyond (i) seed-storage compression and (ii) ordinary unitary
scrambling?

This file was committed after the upstream baseline replay and a reading of the
sources, and before the large-sample comparisons were run. The commit history shows
the order. The authors' own 16-seed result was therefore already known.

## Arms (identical 32-byte seeds, identical local SU(2) layers, identical brickwork)

| Arm | Two-qubit gate | Satisfies YBE | Role |
|---|---|---|---|
| yb | R (upstream) | yes | claim under test |
| cnot | CNOT | no | upstream control |
| dressed | (u⊗v)R, u,v fixed SU(2) | no | same entangling content, YBE broken |
| haar2 | Haar SU(4), drawn from the seed | no | generic scrambler |
| iswap, cz | iSWAP, CZ | no | other Clifford gates |
| swap | SWAP | yes | negative control: YBE holds, no entanglement |
| none | identity | trivially | negative control |
| prng | Gaussian state drawn from the 32-byte seed | n/a | same seed storage, no circuit |

## Decision rules

- A1 Page accuracy. Per-seed difference in half-cut entropy (depth 16, n = 10,
  2048 fresh seeds). ADVANTAGE only if yb exceeds both cnot and dressed with a 95% CI
  excluding 0 and a gap of at least 0.005 nats. NO ADVANTAGE if the 95% CI for
  yb − cnot lies inside ±0.005 nats. INCONCLUSIVE otherwise.
- A2 Scrambling speed. First depth at which the mean half-cut entropy reaches 99% of
  the Page value, n = 4…12. ADVANTAGE only if yb is earlier than cnot and dressed.
- A3 Numerical stability. fp16 and fp32 unitarity error of the composed circuit.
  ADVANTAGE only if yb is lower than cnot.
- A4 Exact arithmetic. Bit growth and time of the exact composed circuit.
  ADVANTAGE only if yb is lower than cnot.
- A5 Coherent gate error. Mean infidelity under matched random over-rotation.
  ADVANTAGE only if yb is lower than cnot with a 95% CI excluding 0.
- A6 Role of the YBE. If the residual is moved away from 0 continuously and Page
  agreement does not change at the point where YBE holds, YBE is not the cause.
- A7 Pure braids. Where YBE does apply (no local layers), does the circuit still
  reproduce the Page curve?

## Amendment 1 (exploratory, written after the A1–A6 results)

Correction: iSWAP satisfies the YBE exactly (residual 0). The table above says "no".
The original line is left in place. iSWAP is therefore a YBE-satisfying gate from a
different entangling class, and dressed is the arm that isolates the YBE.

Trigger: at depths 1–12 yb leads cnot by up to about 0.15 nats, although both reach
99% of Page at the same depth. This could be a real YBE effect, so it is tested here.

Note: exp(iπ/4 P⊗Q) for Paulis P, Q satisfies the YBE exactly when P ≠ Q.

- B1 All nine Pauli axes P⊗Q, upstream Cayley locals, half-cut entropy at depth 4.
- B2 200 random dressings (u⊗v)R, none satisfying the YBE. YBE EXPLAINS THE LEAD only
  if R ranks above at least 95% of them.
- B3 The same comparison with exactly Haar locals from the same 32-byte seed. If the lead is a
  property of the gate it stays. If it comes from the biased Cayley sampling it goes.
- B4 iSWAP against 50 random dressings of iSWAP, same criterion as B2.
- A7 as registered: random braid words and the R brickwork without local layers.

## Amendment 2 (exploratory, written after B1–B4)

B2 was met with upstream Cayley locals (R above 199 of 200 dressings) and B4 was not
(iSWAP below all 50). B2 also mixes two changes: it breaks the YBE and adds local
rotations. A cleaner family is G(p,q) = exp(iπ/4 p·σ ⊗ q·σ) for unit vectors p, q. Every
member is in the CNOT class with no added local rotation, and its YBE residual is
proportional to |p·q|, so it vanishes exactly when p ⊥ q.

- C1 Rank correlation between |p·q| and half-cut entropy at depths 4 and 16, over random
  (p,q), with Cayley locals and with Haar locals. YBE-LINKED if the 95% CI excludes 0.
- C2 Size of the link at depth 16, compared with the gain from switching to iSWAP.

## Amendment 3 (written after C1)

C1 gave a strong link with Cayley locals (Spearman −0.89 to −0.92). It also gave weak
links with Haar locals at depths 4 and 8, where the output law is provably the same for
every gate in the class. All gates in C1 shared one set of 256 seeds, so the bootstrap
over gates understates the error. The C1 intervals are not used for conclusions.

- D1 Repeat C1 with a separate, disjoint seed batch for every gate. The Haar arm is the
  negative control: if its 95% CI excludes 0 at two or more of the three depths, D1 is void.
