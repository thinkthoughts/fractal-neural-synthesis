# RLT-BH-001C, revision 2: corrected header comment

**Status: sealed developer candidate. Independent acceptance is pending, and the pull request has not been opened.**

| Item | Commit |
|---|---|
| New PR candidate, branch `rlt-bh-001c-r2` | `4cf9b3828a8cb483048036818a7359b9b39ecfff` |
| Previous PR candidate, branch `rlt-bh-001c`, accepted 70/70 | `63f5a2454754d63133f625e85ca04848645ec16f` |
| Previous evidence and acceptance record | `5ca9887698775405da438166bba95a21100f9c62`, `14918cf200f6b1cd212c7f855155eac68676f6cf` |
| Upstream pin | `2a93fe5e2dc071697514998f0df4abe8d5d9f402` |

## What changed

One sentence in the header comment of `lean/PublishedCircuitUnitarity.lean` (finding C-F1). It now reads:

> The factor 1/√S need not belong to Z[i], so normalization is interpreted outside the formal Gaussian-integer model.

The file's checksum and byte count are updated in `SHA256SUMS.txt`, `README.md` and `THEOREM_INVENTORY.json`. Everything after the header comment is
byte-identical to the accepted file, and the runner checks this.

**Why this wording.** S = (∏ D²)·2^(L·m). When L·m is even, as in the published circuit (80), √S is an integer and 1/√S is rational. When L·m is odd, √S is
irrational. So neither "√S lies outside Z[i]" (the original comment) nor "1/√S is a fraction" (the replacement proposed in
`rlt/bh-001c-acceptance/`) holds in general. That proposal was not applied, and this revision replaces it.

The earlier 70/70 acceptance covers the previous candidate only. The folders `rlt/bh-001c/` and `rlt/bh-001c-acceptance/` are unchanged.
[PR-BODY.md](PR-BODY.md) is the updated description, with two slots to fill after acceptance: the VPS result and the evidence commit.
The scope, proof summary and checklist evidence in [`rlt/bh-001c/README.md`](../bh-001c/README.md) still apply.

## Independent acceptance

Needs Linux x86_64, git, cargo, Python 3.10 or later with `venv`, 4 GB of free RAM and 5 GiB of free disk.

```bash
git clone -b rlt-bh-001c-r2-evidence https://github.com/thinkthoughts/fractal-neural-synthesis.git bh-001c-rev2
cd bh-001c-rev2 && git checkout --detach <evidence commit>
python3 rlt/bh-001c-r2/accept.py --out ~/bh-001c-rev2-run
```

Accept on `RLT-BH-001C-R2 ACCEPTANCE PASS` with exit 0.

The developer run (`evidence/developer-run/`, code at `c2e38cd`) came from a fresh GitHub clone and passed 73/73, with a disk peak of 1.7 GiB in the
output folder. Cargo's own download cache is extra.
