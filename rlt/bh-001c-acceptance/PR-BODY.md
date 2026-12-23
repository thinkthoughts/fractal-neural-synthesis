## 📋 Summary of Changes

Adds `lean/PublishedCircuitUnitarity.lean`, a standalone Lean 4.21.0 proof that the full Yang–Baxter / Cayley circuit of Paper 7 v6.0 is unitary. Thank you for inviting this contribution.

For a register of 2m qubits, depth L and any integer generators (q, a, b, c), the circuit C satisfies

    ⟨Cψ, Cφ⟩ = S · ⟨ψ, φ⟩,   S = (∏ D(l,k)²) · 2^(L·m),   D = q² + a² + b² + c²

and S > 0 whenever every q ≠ 0. In that case C/√S preserves all inner products.

The file has 8 headline theorems and 42 helpers, with no imports, no `sorry`, no `native_decide` and no warnings. It uses only `propext` and `Quot.sound`. It is also added to the checksum list, theorem inventory, README and Lean CI workflow. Your existing proof files are unchanged.

## 🔬 Motivation & Theoretical Alignment

Theorem 13 proves one Cayley rotation unitary and Theorem 10 proves one R gate unitary. This file composes them by induction over the circuit, which supports two statements in the paper:

- Section 5.2, unitarity for all steps by induction
- Table 5, row 17, norm preservation under U, for the published circuit

**Normalization.** Gates are stored as exact Gaussian integers without their denominators: rotations as D·U and the gate as √2·R. The scale S collects those factors. The final factor 1/√S stays outside the Lean statement: it is a fraction, and the gates in the file have entries in Z[i]. The step from "preserves all inner products up to S" to "C/√S is unitary" is the standard finite-dimensional one.

**Scope and assumptions.**

- The register size is even, n = 2m, as in the paper (n = 10). Odd sizes are outside the theorem.
- The inner-product identity holds for all integers q, a, b, c. Positivity of S, which the normalized circuit C/√S relies on, is proved assuming every q ≠ 0. The published generators use q = 8192.
- Arithmetic is exact. Floating-point error, entropy, the Page curve and physical interpretation are separate.

**Correspondence.** The gate order and wrap-around pair match `run_v6_experiments.py`. The definitions restate `R_int`, `cayleyD` and `cayley00`–`cayley11`, so the file stays import-free and can also go into the v6.1 Zenodo archive next to `BlackHoleV6.lean`.

## 🧪 Verification & Empirical Testing

Base `2a93fe5`, candidate `63f5a24`.

- The checks in `lean4-verify.yml` pass locally. The elan install step was replaced by the Lean 4.21.0 release binaries. The workflow has not yet run on GitHub for this change.
- Two further kernels, Nanoda and OxiLean, accept the headline theorems and everything they depend on.
- A separate Lean file proves that the definitions equal those in `BlackHoleV6.lean`.
- The Lean circuit, run exactly on published seed 0 (10 qubits, depth 16, 240 gates), matches the simulation on all 1,024 amplitudes to 6.5e-16.
- Seven deliberately wrong versions are rejected, covering normalization, gate scale and composition.
- Dan Hawkley replayed the same checks on his own server: 70 of 70 passed. This is a second run of the project's acceptance script, at evidence commit `5ca9887`.

Reproduce with:

    cd lean && sha256sum -c SHA256SUMS.txt && lean PublishedCircuitUnitarity.lean

- [x] `pytest tests/` passes with zero errors. (3 passed)
- [x] Core synthesis runs cleanly (`python -m src.fractal_neuron`). It exits 0 and solves NAND and NOR. Its XOR search ends without reporting a solution, exactly as on the base commit. `python -m src.xor_composite_network` solves XOR on all four inputs.
- [x] Deterministic seeds and reproducibility have been preserved. `src/` and `tests/` are byte-identical to the base, and repeated runs give the same output.

## 📦 Component Checklist
- [ ] `src/` Core Python modules
- [ ] `demos/` Client-side web visualizers
- [ ] `docs/` Scientific reports and manuscripts
- [ ] `tests/` Automated unit tests
- [x] Documentation (`README.md`, `README_TR.md`) updated if applicable: `lean/README.md` only

## 📜 Academic Integrity Confirmation
- [x] My contribution complies with the [CONTRIBUTING.md](CONTRIBUTING.md) guidelines. (conventional commit prefix, `master` target, tests and both synthesizers run)
- [x] The code is original or appropriately cited under open-source MIT / CC-BY-4.0 terms. (new proof, CC-BY-4.0; the gate and rotation definitions restate `BlackHoleV6.lean`, cited in the file header)

**Research and contribution:** Dan Hawkley — research and software contributions using Reading Level Test (RLT). License: CC-BY-4.0.
**AI assistance:** Claude (Anthropic) drafted the Lean proofs, the tests and this text, and ran the developer checks. Dan Hawkley directed the work and is accountable for this submission.
**Policy:** https://rlt-fro.now/ai-policy-rlt-pull-requests/
**Research record:** https://github.com/thinkthoughts/fractal-neural-synthesis/tree/5ca9887698775405da438166bba95a21100f9c62/rlt/bh-001c
