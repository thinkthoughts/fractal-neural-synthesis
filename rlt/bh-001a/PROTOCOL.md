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
