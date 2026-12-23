# Independent verification of Paper 7, v6.0: report for the authors

**Draft. Not sent.** Prepared for Volkan, Zerrin and Daghan Dagli by the RLT project (Dan Hawkley), with AI assistance (Claude).
Paper: Zenodo 10.5281/zenodo.25433516.

This work was possible because the release contains its seeds, scripts, data and Lean source. Every number we tried to
reproduce from them reproduced.

## 1. Reproduced

- All 1,491 telemetry values, to 1e-9, with the unmodified script.
- The 16-seed Page curve (R² = 0.999987) and the CNOT control (R² = 0.999985), also with separately written code.
- Exact Yang–Baxter residual of zero for R.
- Drift of 1.196, 2.13e-5 and 3.90e-14 in fp16, fp32 and fp64. Exact Cayley products stay unitary to 1,000 steps.
- All 20 Lean theorems, with the axioms listed in Table 5. Two further checkers, Nanoda and OxiLean, also accept them.

## 2. Places where the text and the evidence differ

| Where | Text | Evidence | Possible wording or fix |
|---|---|---|---|
| Section 5.2 | R is "non-Clifford-compatible" | R = exp(iπ/4 Y⊗X) is a Clifford gate and equals CNOT up to one-qubit gates | If the meaning is "usable with non-Clifford layers", say so. CNOT shares that property |
| Section 5.2 | Theorem 13 proves unitarity for all steps by induction | It proves one step | The claim is true. We have a Lean proof for any number of steps, and for the whole circuit, that you are welcome to use |
| Table 5, row 17 | Includes ‖Uψ‖ = ‖ψ‖ | The Lean statement contains no U | Drop the clause, or add the theorem |
| Table 5, row 14 | Determinant of the explicit 8×8 matrix | A scalar recurrence is evaluated, giving the correct value 9 | Add a theorem linking the two |
| Table 2, Haar row | Dense unitaries, 16,777,216 bytes | The script samples 16,384-byte random states | Relabel the row |
| Section 7 | 40-core R² = 0.9822 | After t = 0.5 the model entropy is set from the reference curve | Describe it as a parametrised curve, not a test |
| Repository | `LICENSE` is BSL 1.1 | `.zenodo.json` says CC-BY-4.0 | State which applies to what |

## 3. Findings beyond the paper

These are our results, from tests with rules fixed in advance except where marked.

- **R and CNOT perform alike.** On fresh seeds they reach the Page value at the same depth, and gate errors affect them alike. The storage saving comes from the seed, as the paper says, and applies to both.
- **Some gates in this family scramble much faster than others**, by up to 0.67 nats at 14 qubits, when rotations use the paper's Cayley rule.
- **The Yang–Baxter equation is not the cause.** Gates that break it do equally well when successive gate axes stay perpendicular. R has this property, and so does CNOT.
- **Exploratory:** every Yang–Baxter solution we found in the CNOT class has perpendicular axes (300 of 300). We have no proof.
- The effect vanishes when rotations are sampled uniformly.

## 4. Outside our tests

We did not assess the horizon, firewall, mass-inflation, moonshine or QPO interpretations. The paper presents these as toy models or
hypotheses, and nothing here supports or contradicts them. The 40-core run time needs your hardware.

## 5. Questions

1. What did "non-Clifford-compatible" intend?
2. Was a norm-preservation theorem planned for Theorem 17? `matVec` is defined there and unused.
3. Is the Cayley rule's departure from uniform sampling deliberate? It is what makes the choice of gate matter.
4. Which licence covers the Lean source and scripts in the Zenodo archive?
5. Would a Lean contribution covering whole-circuit unitarity be welcome?
