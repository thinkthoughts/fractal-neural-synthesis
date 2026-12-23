# Upstream pull request draft

**Status: not opened.** It waits for Dan's independent acceptance.

- **From:** `thinkthoughts:rlt-bh-001c`
- **To:** `pCwOrM/fractal-neural-synthesis:master`

**Title**

```text
feat(lean): prove whole-circuit unitarity for the Paper 7 brickwork
```

**Description** (replace `<VPS result>` once the acceptance run is done)

```markdown
## 📋 Summary of Changes

Adds `lean/PublishedCircuitUnitarity.lean`, a standalone Lean 4.21.0 proof that the full Yang–Baxter / Cayley circuit of Paper 7 v6.0 is unitary. Thank you for inviting this contribution.

For a register of 2m qubits, depth L and any integer generators (q, a, b, c), the circuit C satisfies

    ⟨Cψ, Cφ⟩ = S · ⟨ψ, φ⟩,   S = (∏ D(l,k)²) · 2^(L·m),   D = q² + a² + b² + c²

and S > 0 whenever every q ≠ 0. So C/√S preserves all inner products.

The file has 8 headline theorems and 42 helpers, with no imports, no `sorry`, no `native_decide` and no warnings. It uses only `propext` and `Quot.sound`. It is also added to the checksum list, theorem inventory, README and Lean CI workflow. Your existing proof files are unchanged.

## 🔬 Motivation & Theoretical Alignment

Theorem 13 proves one Cayley rotation unitary and Theorem 10 proves one R gate unitary. This file composes them by induction over the circuit, which supports two statements in the paper:

- Section 5.2, unitarity for all steps by induction
- Table 5, row 17, norm preservation under U, for the published circuit

**Normalization.** Gates are stored as exact Gaussian integers without their denominators: rotations as D·U and the gate as √2·R. The scale S collects those factors. The final 1/√S stays outside the Lean statement, because √S lies outside Z[i].

**Correspondence.** The gate order and wrap-around pair match `run_v6_experiments.py`. The definitions restate `R_int`, `cayleyD` and `cayley00`–`cayley11`, so the file stays import-free and can also go into the v6.1 Zenodo archive next to `BlackHoleV6.lean`.

**Limits.** The theorem covers even register sizes and exact arithmetic. Floating-point error, entropy, the Page curve and physical interpretation are separate.

## 🧪 Verification & Empirical Testing

Base `2a93fe5`, candidate `b79c1e1`.

- Every step of `lean4-verify.yml` passes locally, using the Lean 4.21.0 release binaries.
- Two further kernels, Nanoda and OxiLean, accept the proof.
- A separate Lean file proves that the definitions equal those in `BlackHoleV6.lean`.
- The Lean circuit, run exactly on published seed 0 (10 qubits, depth 16, 240 gates), matches the simulation on all 1,024 amplitudes to 6.5e-16.
- Seven deliberately wrong versions are rejected, covering normalization, gate scale and composition.
- Independent replay on Dan's server: `<VPS result>`

Reproduce with:

    cd lean && sha256sum -c SHA256SUMS.txt && lean PublishedCircuitUnitarity.lean

- [x] `pytest tests/` passes with zero errors.
- [x] Core synthesis runs cleanly (`python -m src.fractal_neuron`).
- [x] Deterministic seeds and reproducibility have been preserved.

## 📦 Component Checklist
- [ ] `src/` Core Python modules
- [ ] `demos/` Client-side web visualizers
- [ ] `docs/` Scientific reports and manuscripts
- [ ] `tests/` Automated unit tests
- [x] Documentation updated (`lean/README.md`)

## 📜 Academic Integrity Confirmation
- [x] My contribution complies with the [CONTRIBUTING.md](CONTRIBUTING.md) guidelines.
- [x] The code is original or appropriately cited under open-source MIT / CC-BY-4.0 terms.

**Research and contribution:** Dan Hawkley — research and software contributions using Reading Level Test (RLT). License: CC-BY-4.0.
**AI assistance:** Claude (Anthropic) drafted the Lean proofs, the tests and this text, and ran the developer checks. Dan Hawkley directed the work and is accountable for this submission.
**Policy:** https://rlt-fro.now/ai-policy-rlt-pull-requests/
**Research record:** https://github.com/thinkthoughts/fractal-neural-synthesis/tree/rlt-bh-001c-evidence/rlt/bh-001c
```

## Before opening

1. Fill in the VPS result.
2. Check that upstream master is still `2a93fe5`. If it has moved, the candidate needs a rebase and a new acceptance run.
3. Confirm CC-BY-4.0 for the contributed file. It is Dan's licence to grant, and it matches the Zenodo licence Volkan confirmed.
4. The commit author is currently `Claude <noreply@anthropic.com>`. The commit message, file header and README credit Dan and RLT. To have GitHub credit Dan's account as commit author, amend the author, which changes the commit hash and needs a new acceptance run.

`docs/lean4_theorem_registry.json` and `corpus.html` list theorem counts and come from the maintainers' own build script, so the candidate leaves them alone.
