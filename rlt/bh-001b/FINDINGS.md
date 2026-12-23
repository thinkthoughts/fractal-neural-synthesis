# RLT-BH-001B findings

Status: developer evidence candidate. Independent acceptance is pending. AI-assisted (Claude), directed by Dan Hawkley.
Rules were registered before any run on fresh seeds: `REGISTRATION.md`, commit `913b5ec`.

## Main result

**The scrambling effect found in 001A is real, and the Yang–Baxter equation (YBE) is not what drives it.**
What predicts it is κ, the overlap between the axes of successive gates on a shared qubit. κ = 0 means the
successive generators anticommute. In the CNOT class, every YBE solution found has κ = 0, so the YBE is one way to
get the effect. Bare CNOT breaks the YBE, also has κ = 0, and scrambles about as well as the published gate R.

## B3. Registered hypotheses

| Id | Question | Outcome |
|---|---|---|
| H1 | Does the 001A effect hold on fresh seeds at n = 6–14? | CONFIRMED at all five sizes |
| H1c | Does it vanish with Haar rotations? | VALID control at all five sizes |
| H2 | With κ fixed at 0, does satisfying the YBE help? | YBE ADDS NOTHING at all five sizes |
| H3 | Does the effect need the YBE? | NOT NEEDED: present at three angles where no gate satisfies it |
| H4 | What predicts entropy across 150 random gates? | κ: R² = 0.913. YBE residual: R² = 0.006 |
| H5 | Does the effect grow with sampling bias? | NOT ESTABLISHED under the registered rule (see below) |
| H6 | Do YBE-satisfying gates win in the iSWAP class? | Depends on size: slower at n = 8, undecided at 10, faster at 12 |
| H7 | Do named Clifford gates follow κ? | AS PREDICTED |
| H8 | Do YBE solutions in the CNOT class always have κ = 0? | SUPPORTED: 300 of 300 numerical solutions |
| A5 | Is R more robust to gate errors? | NO ADVANTAGE at 0.01, 0.03 and 0.1 rad |

**H1 and H2.** Mean half-cut entropy (nats) at depth n, published sampling, 24 gates per group, 64 fresh seeds per gate.

| n | A: YBE holds, κ = 0 | B: YBE broken, κ = 0 | C: YBE broken, κ = 1 | A − C [99%] |
|---|---|---|---|---|
| 6 | 1.536 | 1.538 | 1.392 | 0.144 [0.129, 0.160] |
| 8 | 2.195 | 2.201 | 1.961 | 0.234 [0.216, 0.251] |
| 10 | 2.830 | 2.831 | 2.437 | 0.393 [0.373, 0.413] |
| 12 | 3.526 | 3.525 | 3.014 | 0.512 [0.490, 0.534] |
| 14 | 4.171 | 4.177 | 3.499 | 0.672 [0.645, 0.700] |

**H5 missed its rule.** The gap was 0.004, 0.001, 0.010, 0.072, 0.181 and 0.573 nats as sampling moved away from
Haar. The rule required increasing order from the first point, and the first two are reversed. Both are
within error of zero, and the later rise is large. The verdict stays as registered. A new test would need a rule that allows for
noise near zero.

**H7.** Differences from R at n = 10, depth 10, on 1,024 paired seeds.

| Gate | YBE holds | Entropy minus R (nats) |
|---|---|---|
| CNOT dressed to equal R | yes | 0 |
| Bare CNOT | no | −0.008 |
| Generator Z⊗X at π/4 | yes | −0.011 |
| CZ | no | −0.462 |
| Generator Z⊗Z at π/4 | no | −0.463 |
| iSWAP | yes | +0.115 |
| SWAP, identity | yes | no entanglement |

The paper's CNOT control is therefore a strong one. A CZ control would have made R look far better, for a reason unrelated to the YBE.

**A5.** On 2,048 fresh paired seeds, R's infidelity is slightly higher than CNOT's at all three error sizes, by 0.2% to 0.5% of its value.
The intervals exclude zero and lie well inside the 2% margin. This replaces the 001A wording (K4).

## B2. Whole-circuit theorems

`lean/RltBh001b.lean` has 54 theorems for core Lean 4.21.0, with standard axioms only.

- `circuit_unitary`: any circuit of scaled-unitary one- and two-qubit gates, on any number of qubits, preserves inner products up to an explicit integer factor.
- `published_unitary`: the same for the published brickwork, for every register size, depth and integer generator.
- `circuit_local_equivalence`: in any circuit, replacing every R by the dressed CNOT changes the state only by a scalar.
- Evaluated on published seed 0 (n = 4, two layers), the Lean circuit matches the simulator to 2e-16.

`CORRESPONDENCE.md` keeps bare CNOT, dressed CNOT and braid-compatible generators apart.

## B1. Verification integrity

- The 001A axiom audit accepted theorems resting on unknown axioms. This is reproduced, fixed, and tested on six bad theorems.
- The 001A rule for A5 accepted an undecided case. This is reproduced and fixed. The sealed 001A data give NO ADVANTAGE under the corrected rule.
- Nanoda and OxiLean both accept all three Lean files, including all 20 published theorems. Both reject a swapped statement. Nanoda refuses an unlisted axiom; OxiLean's plain replay leaves that to the audit.

No 001A verdict changes. Two 001A statements are corrected: "YB slightly worse" and "reverses for iSWAP". See `CORRECTIONS-001A.md`.

## Outstanding gaps

- Independent replay on Dan's VPS. The 001A PASS is registered from Dan's report; its files are not held here.
- H4 to H8 cover n = 10 only, except H6. Nothing beyond n = 14 was tested.
- κ is an empirical predictor. The entropy gain has not been derived from it, and H8 is numerical, not a proof.
- No literature search was done on κ or related measures. Novelty is not claimed.
- The iSWAP size dependence is unexplained.
- The Lean exporter was ported to 4.21.0 with a four-place patch. A separate checker confirms its output against Lean's own terms.
- The physical claims of the paper remain outside what these tests can decide.

## Proposed RLT-BH-001C priorities

1. Derive the averaged entropy growth from κ and the sampling bias, and prove "YBE implies κ = 0" in the CNOT class.
2. Search the literature for κ before describing it as new.
3. Repeat H5 with a noise-tolerant rule, and explain the iSWAP result.
4. Decide with Dan when to send `AUTHOR-REPORT.md`.
