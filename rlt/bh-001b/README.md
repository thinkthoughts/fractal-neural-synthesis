# RLT-BH-001B

Follow-up to [RLT-BH-001A](../bh-001a/README.md): corrected checks, whole-circuit Lean theorems, and a preregistered test of the scrambling effect.

**Status: developer evidence candidate, independent acceptance pending.** Start with [FINDINGS.md](FINDINGS.md).

| File | Content |
|---|---|
| `FINDINGS.md` | Results, gaps, 001C proposals |
| `ACCEPTANCE-001A.json` | Registration of the 001A independent VPS PASS |
| `CORRECTIONS-001A.md` | Defects in 001A checks and wording, with their corrections |
| `REGISTRATION.md` | Hypotheses and decision rules, fixed before fresh-seed runs |
| `CORRESPONDENCE.md` | Bare CNOT, dressed CNOT and braid-compatible generators kept apart |
| `AUTHOR-REPORT.md` | Draft for the authors. Not sent |
| `lean/`, `scripts/`, `axioms.json`, `sources.json` | Lean files, study code, registered axiom sets, pins |
| `evidence/` | Exploration, sealed results, clean-clone developer run |

## Independent acceptance

Needs Linux x86_64, git, a C compiler, cargo, Python 3.10 or later with `venv`, 4 GB of free RAM and 5 GiB of free disk.

```bash
COMMIT=<commit to accept>
git clone -b rlt-bh-001b https://github.com/thinkthoughts/fractal-neural-synthesis.git bh-001b
cd bh-001b && git checkout --detach "$COMMIT"
python3 rlt/bh-001b/accept.py --out ~/bh-001b-run
```

Accept on `RLT-BH-001B ACCEPTANCE PASS` with exit 0. Exit 1 means a check disagreed. Exit 3 means a step could not run.
To reuse kernels you have already built, add `--nanoda PATH/nanoda_bin --oxilean PATH/oxilean-verify`. `--nanoda` needs the
native `nanoda_bin`, not the per-declaration harness.

The developer run (`evidence/developer-run/`, code at `4adbf06`) passed 49/49 in under 10 minutes on two cores, with peaks of 1.8 GiB
of disk in the output folder and 2.6 GB of RAM. Cargo's own download cache is extra.

The runner downloads only the parts of Lean it uses and deletes each build after use. Keep `acceptance.json`, `SHA256SUMS`,
`logs/` and `results/`; `work/` can be deleted. A PASS confirms that the evidence reproduces, including the H5 rule that was missed.
