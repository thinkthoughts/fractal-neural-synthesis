# Author reconciliation, RLT-BH-001

**Source.** Volkan Dağlı's public response of 23 December 2026, as relayed by Dan Hawkley in the instruction that opened
RLT-BH-001C. This session searched for the original post and did not find it, so the wording below is a summary. The link is
to be added by Dan. `reconciliation.json` holds the same record in machine-readable form.

**Response to:** the [author report](https://github.com/thinkthoughts/fractal-neural-synthesis/blob/dfe7a960524152cb61501f454c49002d25661b24/rlt/bh-001-report/AUTHOR-REPORT.md) at commit `dfe7a96`.

## Findings: acknowledged and implemented are tracked separately

"Implemented" needs a published change that we have checked. On 23 December 2026 the latest Zenodo version is still 6.0, and upstream
master (`2a93fe5`) carries no v6.1 change.

| Section 2 finding | Acknowledged | Fix committed to v6.1 | Implemented |
|---|---|---|---|
| "Non-Clifford-compatible" wording for R | Yes | Yes | Pending |
| Theorem 13 cited for all steps | Yes | Yes | Pending. The 001C contribution supplies the proof |
| Table 5, row 17: norm preservation under U | Yes | Yes | Pending. The 001C contribution proves it for the published circuit |
| Table 5, row 14: determinant and matrix link | Yes | Yes | Pending |
| Table 2: Haar row label | Yes | Yes | Pending |
| Section 7: 40-core R² description | Yes | Yes | Pending |
| Repository licence | Yes | Yes | Clarified for the Zenodo Lean proofs and scripts: CC-BY-4.0. A repository change is pending |

## Answers to our questions

| Question | Status |
|---|---|
| 1. Meaning of "non-Clifford-compatible" | Finding accepted; the specific answer was not relayed |
| 2. Norm-preservation theorem for Theorem 17 | Finding accepted; the specific answer was not relayed |
| 3. Non-uniform Cayley sampling | Answered: the Cayley map was chosen for exact Q[i] arithmetic without trigonometric functions |
| 4. Licence of the Zenodo Lean source and scripts | Answered: CC-BY-4.0 |
| 5. Whole-circuit Lean contribution | Answered: explicitly welcomed as a PR, with attribution to Dan Hawkley and RLT |

## What the response covers

It covers the Section 2 findings. Nothing relayed to this session addresses Section 3 (axis overlap, H5, iSWAP), so those
results keep their registered status: empirical under the tested conditions, H5 NOT ESTABLISHED, iSWAP mixed.
