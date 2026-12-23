# RLT-BH-001A

Independent verification of Paper 7 v6.0 (Dagli, Dagli, Dagli, [Zenodo 25433516](https://doi.org/10.5281/zenodo.25433516)).

**Status: developer evidence candidate, independent acceptance pending.** Start with [FINDINGS.md](FINDINGS.md).

| File | Content |
|---|---|
| `FINDINGS.md` | Answer, findings, gaps, 001B proposals |
| `PROTOCOL.md` | Decision rules and amendments |
| `claims.json` | 20 claims with PASS, FAIL, BLOCKED or INCONCLUSIVE |
| `CORRESPONDENCE.md` | Written, kernel-checked, measured and interpreted content, side by side |
| `sources.json`, `LICENSES.md` | Pins, hashes, licence review |
| `scripts/`, `lean/` | Independent code and Lean statements |
| `evidence/results/` | Development results |
| `evidence/developer-run/` | Clean-clone acceptance run by the developer session |
| `SHA256SUMS` | Seal over every other file here |

No upstream file is copied or changed. `accept.py` downloads the Zenodo archives and checks their hashes.

## Independent acceptance

Needs Linux x86_64, Python 3.10 or later with `venv`, 2 GB of free RAM, 5 GB of free disk and
network access. The developer run peaked under 1 GB of RAM and took about 7 minutes on two cores.

```bash
COMMIT=<commit to accept>
git clone -b rlt-bh-001a https://github.com/thinkthoughts/fractal-neural-synthesis.git bh-001a
cd bh-001a && git checkout --detach "$COMMIT"
python3 rlt/bh-001a/accept.py --out ~/bh-001a-run
```

Accept on `RLT-BH-001A ACCEPTANCE PASS: 31/31 checks`, exit 0. Exit 1 means a check disagreed. Exit 3 means a
step could not run. Keep `~/bh-001a-run/acceptance.json`, `SHA256SUMS`, `logs/` and `results/`; `work/` and
`src/` can be deleted. A PASS confirms that the evidence reproduces. It does not mean every upstream claim passed.
