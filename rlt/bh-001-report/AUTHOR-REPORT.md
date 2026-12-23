# Independent verification of Paper 7, v6.0: report for the authors

**Final text, 2026-12-22. Not yet sent.** Prepared for Volkan, Zerrin and Daghan Dagli by the RLT project (Dan Hawkley), with
AI assistance (Claude). Paper: [Zenodo 10.5281/zenodo.25433516](https://doi.org/10.5281/zenodo.25433516).

Your release includes its seeds, scripts, data and Lean source, which made this work possible. The published experiment values and
all 20 Lean theorems reproduced. We also found some places where the text says more than the evidence shows, and some new
results about which gates scramble fastest.

The evidence passed replay on a separate server: 31 of 31 checks for the first stage and 49 of 49 for the second.

## 1. Reproduced

- All 1,491 telemetry values compared, to 1e-9, using your unmodified script.
- The 16-seed Page curve (R² = 0.999987) and the CNOT control (R² = 0.999985), also with separately written code.
- An exact Yang–Baxter residual of zero for R.
- Unitarity drift after 1,000 steps of 1.196, 2.13e-5 and 3.90e-14 in fp16, fp32 and fp64.
- Exact Cayley products, which we extended from 50 steps to 1,000. They stay exactly unitary.
- All 20 Lean theorems, with the axioms listed in Table 5. Two further proof checkers, Nanoda and OxiLean, also accept them.

## 2. Where the text and the evidence differ

| Where | Text | Evidence | Suggested change |
|---|---|---|---|
| Section 5.2 | R is "non-Clifford-compatible" | R = exp(iπ/4 Y⊗X) is a Clifford gate, and equals CNOT up to one-qubit gates | If the meaning is "usable with non-Clifford layers", say so. CNOT shares that property |
| Section 5.2 | Theorem 13 proves unitarity for all steps by induction | Theorem 13 covers one step | Cite a proof for many steps. The claim is true, and we have a Lean proof you are welcome to use |
| Table 5, row 17 | Includes ‖Uψ‖ = ‖ψ‖ | The Lean statement contains no U | Drop the clause, or add the theorem |
| Table 5, row 14 | Determinant of the explicit 8×8 matrix | Lean evaluates a scalar recurrence, which gives the correct value 9 | Add a theorem linking the recurrence to the matrix |
| Table 2, Haar row | Dense unitaries of 16,777,216 bytes | The script samples random states of 16,384 bytes | Relabel the row |
| Section 7 | 40-core R² = 0.9822 | The number reproduces. After t = 0.5 the model entropy is set from the reference curve plus a small term | Describe it as a parametrised curve rather than an independent test |
| Repository licence | `LICENSE` is BSL 1.1 | `.zenodo.json` says CC-BY-4.0 | State which licence covers what |

## 3. Comparing R with other gates

These are our own results. Except where marked, the decision rules were fixed before the runs. Entropy is half-cut entropy in nats.

### R and CNOT perform alike

- Both reach 99% of the Page value at the same depth for 4, 6, 8, 10 and 12 qubits.
- At 10 qubits and depth 16, R is ahead by 0.0018 nats, inside the ±0.005 margin set in advance as "no advantage".
- Gate errors affect both almost equally. R's infidelity is 0.2% to 0.5% higher in relative terms.
- The storage saving comes from the 32-byte seed and applies equally to both.

### Axis overlap predicts entropy under the conditions we tested

We looked at gates with the same entangling power as CNOT. Each acts along one axis on each qubit. **Axis overlap** measures
how closely the axes of successive gates on a shared qubit line up: 0 for perpendicular, 1 for parallel. R and CNOT both have overlap 0.

| Test, with your Cayley rotation rule | Result |
|---|---|
| Overlap 0 against overlap 1, at 6, 8, 10, 12 and 14 qubits, depth equal to qubit count | Overlap 0 is higher at every size, by 0.14 to 0.67 nats |
| Overlap 0 with the Yang–Baxter equation satisfied, against overlap 0 with it broken | No difference at any size, within ±10% of the gap above |
| 150 random gates at 10 qubits | Overlap accounts for 91% of the variation in entropy (linear fit). The Yang–Baxter residual accounts for 0.6% |
| The first comparison again, with uniform (Haar) rotations | No gap detected, within ±10% of the Cayley gap |

So in these tests, satisfying the Yang–Baxter equation gave no measurable extra entropy once overlap was fixed at 0.

**Limits.** Axis overlap is an empirical predictor for this gate class, circuit layout, rotation rule and size range. We have not
derived it, and we make no claim that it is the cause in general. We have not searched the literature, so we do not claim it is new.

### Results that did not fit a simple picture

- **Sampling bias: not established.** We predicted that the overlap gap would grow steadily as rotations moved away from uniform.
  The gaps were 0.004, 0.001, 0.010, 0.072, 0.181 and 0.573 nats. The first two are out of order, though both are within error of
  zero, so the prediction failed the rule we had set.
- **iSWAP: mixed.** Among gates with iSWAP's entangling power, those satisfying the Yang–Baxter equation were slower at 8 qubits, undecided
  at 10 and faster at 12. We cannot explain this yet.

### Exploratory

All 300 numerical solutions of the Yang–Baxter equation that we found among CNOT-type gates have overlap 0. The search was run once
for exploration and once under a fixed rule. This is numerical evidence, not a proof.

## 4. Outside our tests

We did not assess the horizon, firewall, mass-inflation, moonshine or QPO interpretations. Nothing here supports or contradicts them.
We did not test the 40-core run time, which needs your hardware.

## 5. Questions for you

1. What did you intend by "non-Clifford-compatible"?
2. Was a norm-preservation theorem planned for Theorem 17? `matVec` is defined in the file and unused.
3. Was it a deliberate choice that the Cayley rule samples rotations non-uniformly? In our tests the overlap gap appeared with that rule and not with uniform rotations.
4. Which licence covers the Lean source and scripts in the Zenodo archive?
5. Would you welcome a Lean contribution proving unitarity for the whole circuit, at every qubit count and depth?

## Evidence

- [Stage 1, RLT-BH-001A](https://github.com/thinkthoughts/fractal-neural-synthesis/tree/38ac601770c2893ec600d4c47f4a6cb0d30c91c2/rlt/bh-001a): reproduction and first comparisons
- [Stage 2, RLT-BH-001B](https://github.com/thinkthoughts/fractal-neural-synthesis/tree/e6edb63a473a07a20c7a04da36b35b1621da253d/rlt/bh-001b): registered tests and Lean proofs. Where its wording is broader than this report, this report governs
