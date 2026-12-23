# RLT-BH-001C: author reconciliation and upstream Lean contribution

**Status: sealed developer candidate. Independent acceptance is pending, and the pull request has not been opened.**

| Item | Where |
|---|---|
| Pull-request candidate | branch [`rlt-bh-001c`](https://github.com/thinkthoughts/fractal-neural-synthesis/tree/rlt-bh-001c), commit `63f5a2454754d63133f625e85ca04848645ec16f` |
| Author and licence | Dan Hawkley (`thinkthoughts`), AI assistance by Claude credited, CC-BY-4.0 |
| Upstream pin | `pCwOrM/fractal-neural-synthesis` master at `2a93fe5e2dc071697514998f0df4abe8d5d9f402` |
| Author response, acknowledged against implemented | [AUTHOR-RECONCILIATION.md](AUTHOR-RECONCILIATION.md) |
| PR title and description | [PR-DRAFT.md](PR-DRAFT.md) |
| Next research, proposed only | [PROPOSED-001D.md](PROPOSED-001D.md) |

This revision replaces candidate `b79c1e1` and evidence `81cd6cd`. Only the commit author and message changed; the file tree is identical.
The runner now also tests the PR checklist.

The candidate holds only the contribution. All RLT evidence is on this separate branch.

## Why `lean/` is the destination

The Paper 7 source `BlackHoleV6.lean` is on Zenodo and absent from the repository. Upstream keeps standalone, import-free Lean 4.21.0
proofs in `lean/`, with checksums, an inventory and CI that rejects any warning. The contribution follows those rules, so the 001B
proof was rewritten without `grind`, which prints a warning in 4.21.0. The rewrite also removes `Classical.choice`.

## What is proved

| Theorem | Statement |
|---|---|
| `gate_preserves_inner` | A gate with G†G = s·I satisfies ⟨Gψ, Gφ⟩ = s⟨ψ, φ⟩ on the full register |
| `circuit_preserves_inner` | For any list of such gates, the scales multiply |
| `rotation_unitary`, `R_int_unitary` | Scale D² for a Cayley rotation and 2 for R |
| `published_scale`, `published_scale_pos` | S = (∏ D²)·2^(L·m), and S > 0 when every q ≠ 0 |
| `published_circuit_unitary` | The published circuit satisfies ⟨Cψ, Cφ⟩ = S⟨ψ, φ⟩ |
| `published_bonds_ten` | The gate positions at n = 10 match the published script |

Preserving all inner products up to S > 0 makes C/√S unitary, because the space is finite-dimensional. That last step is standard and is
stated in the file header, outside the formal theorem.

**Scope:** even register sizes n = 2m and exact arithmetic. The identity holds for all integer generators; S > 0 needs every q ≠ 0.

## Evidence

- `lean/Bridge.lean` proves that the gate and rotation definitions equal those in `BlackHoleV6.lean`.
- `lean/Refutations.lean` proves wrong versions false: scale 1 or 4 for R, D for D², added scales, a missing gate factor, one qubit used twice.
- `scripts/evaluate.py` runs the Lean circuit exactly on published seed 0 at n = 10, depth 16, and compares all amplitudes with the simulation.
- `accept.py` also runs every tested PR checklist item on base and candidate, replays upstream's Lean CI steps, checks the axioms, replays every export in Nanoda and OxiLean, and compares each export with Lean's own terms.

## Independent acceptance

Needs Linux x86_64, git, cargo, Python 3.10 or later with `venv`, 4 GB of free RAM and 5 GiB of free disk.

```bash
git clone -b rlt-bh-001c-evidence https://github.com/thinkthoughts/fractal-neural-synthesis.git bh-001c
cd bh-001c && git checkout --detach <evidence commit>
python3 rlt/bh-001c/accept.py --out ~/bh-001c-run
```

Accept on `RLT-BH-001C ACCEPTANCE PASS` with exit 0. Exit 1 means a check disagreed. Exit 3 means a step could not run. To reuse existing
kernels, add `--nanoda PATH/nanoda_bin --oxilean PATH/oxilean-verify`. The runner fetches the candidate by its commit hash.

The developer run (`evidence/developer-run/`, code at `96c6b1f`) came from a fresh GitHub clone and passed 70/70 in under 10 minutes on two cores,
with a disk peak of 1.8 GiB in the output folder. Cargo's own download cache is extra.
