#!/usr/bin/env python3
"""RLT-BH-001C independent acceptance of the pull-request candidate.

    python3 accept.py --out ~/bh-001c-rev2-run

Exit 0 PASS, 1 FAIL (a check disagreed), 3 INCONCLUSIVE (a step could not run).
Needs git, a C compiler, cargo, Python 3.10+ with venv, 4 GB of free RAM and 5 GiB of free disk.
Existing kernels can be reused with --nanoda and --oxilean; their digests are recorded.
"""
import argparse, hashlib, json, os, pathlib, platform, re, resource, shutil, subprocess, sys, tarfile, threading, time, urllib.request, venv, zipfile
HERE = pathlib.Path(__file__).resolve().parent; A, B, REP = (HERE.parent / d for d in ("bh-001a", "bh-001b", "bh-001-report")); PREV, PACC = HERE.parent / "bh-001c", HERE.parent / "bh-001c-acceptance"; sys.path.insert(0, str(B / "scripts")); sys.dont_write_bytecode = True
from rules import axiom_audit, export_axioms, export_counts   # sealed 001B rules, unchanged
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True)
for o, h in (("lean-bin", "Lean 4.21.0 bin directory"), ("python", "interpreter with numpy>=2, scipy, zstandard, pyyaml, matplotlib, pytest, flake8"), ("nanoda", "nanoda_bin built from the pin"), ("oxilean", "oxilean-verify built from the pin")): ap.add_argument("--" + o, help=h)
ap.add_argument("--candidate-url", help="fetch the candidate from another clone (same pinned commit)")
args = ap.parse_args(); OUT = pathlib.Path(args.out).expanduser().resolve()
if OUT.exists() and any(OUT.iterdir()): sys.exit(f"{OUT} is not empty; choose a new directory")
W = OUT / "work"
for d in ("logs", "results", "work"): (OUT / d).mkdir(parents=True, exist_ok=True)
SRC = json.loads((HERE / "sources.json").read_text()); AX = json.loads((HERE / "axioms.json").read_text()); checks = []; peak = [0]
ENV = dict(os.environ, OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2", PYTHONDONTWRITEBYTECODE="1")
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def watch():
    while True:
        t = 0
        for r, _, fs in os.walk(OUT):
            for f in fs:
                try: t += os.lstat(os.path.join(r, f)).st_blocks * 512
                except OSError: pass
        peak[0] = max(peak[0], t); time.sleep(4)
threading.Thread(target=watch, daemon=True).start()
def download(url, dst):
    for k in range(5):
        try:
            with urllib.request.urlopen(url, timeout=300) as r, open(dst, "wb") as f: shutil.copyfileobj(r, f)
            return
        except OSError as e:
            if k == 4: raise
            print(f"             download failed ({e}); retrying", flush=True); time.sleep(20 * (k + 1))
def record(n, s, d=""): checks.append({"check": n, "status": s, "detail": str(d)[:500]}); print(f"{s:12} {n}  {str(d)[:150]}", flush=True)
def test(n, ok, d=""): record(n, "PASS" if ok else "FAIL", d); return ok
def sh(name, cmd, cwd=None, env=ENV, out=None):
    t = time.time(); f = open(out, "w") if out else subprocess.PIPE
    p = subprocess.run([str(c) for c in cmd], cwd=cwd, env=env, text=True, stdout=f, stderr=subprocess.PIPE if out else subprocess.STDOUT)
    txt = (p.stderr if out else p.stdout) or ""; (OUT / "logs" / f"{name}.log").write_text(f"$ {' '.join(map(str, cmd))}\n{txt}\nexit {p.returncode}; {time.time()-t:.1f} s\n"); p.text = txt; return p
def finish():
    bad = any(c["status"] == "FAIL" for c in checks); inc = any(c["status"] == "BLOCKED" for c in checks); code = 1 if bad else 3 if inc else 0; v = {0: "PASS", 1: "FAIL", 3: "INCONCLUSIVE"}[code]
    git = subprocess.run(["git", "-C", HERE, "rev-parse", "HEAD"], text=True, capture_output=True).stdout.strip(); n = [c for c in checks if c["status"] != "NOTE"]
    json.dump({"verdict": v, "commit": git, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "platform": platform.platform(), "python": sys.version.split()[0], "peak_child_rss_mb": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024, "peak_output_disk_mib": peak[0] >> 20, "checks": checks}, open(OUT / "acceptance.json", "w"), indent=1)
    fs = sorted(p for d in ("logs", "results") for p in (OUT / d).rglob("*") if p.is_file()) + [OUT / "acceptance.json"]
    (OUT / "SHA256SUMS").write_text("".join(f"{sha(p)}  {p.relative_to(OUT)}\n" for p in fs))
    print(f"\nRLT-BH-001C-R2 ACCEPTANCE {v}: {sum(c['status'] == 'PASS' for c in n)}/{len(n)} checks, peak disk {peak[0] / 2**30:.1f} GiB, evidence in {OUT}"); sys.exit(code)
def seal_ok(d): return [l for l in (d / "SHA256SUMS").read_text().splitlines() if not (d / l[66:]).is_file() or sha(d / l[66:]) != l[:64]]

free = shutil.disk_usage(OUT).free / 2**30
if free < 5: record("resources", "BLOCKED", f"{free:.1f} GiB free"); finish()
test("resources", True, f"{free:.1f} GiB free")
test("001C-R2 seal", not seal_ok(HERE), seal_ok(HERE) or "all files match")
reg = {a["milestone"]: a["candidate_seal_sha256"] for a in json.loads((REP / "ACCEPTANCE.json").read_text())["acceptances"]}
test("sealed 001A and 001B evidence unchanged", sha(A / "SHA256SUMS") == reg["RLT-BH-001A"] and sha(B / "SHA256SUMS") == reg["RLT-BH-001B"] and not seal_ok(A) and not seal_ok(B) and not seal_ok(REP))

old = json.loads((PACC / "ACCEPTANCE.json").read_text()); test("previous 001C evidence and acceptance record unchanged", sha(PREV / "SHA256SUMS") == old["evidence_seal_sha256"] and not seal_ok(PREV) and not seal_ok(PACC))

# ---- tools
try:
    if args.python: py = args.python
    else:
        venv.create(W / "venv", with_pip=True); py = W / "venv/bin/python"
        if sh("pip", [py, "-m", "pip", "install", "-q", "--no-cache-dir", "numpy>=2,<3", "scipy", "zstandard", "pyyaml", "matplotlib>=3.8", "pytest", "flake8"]).returncode: raise RuntimeError("pip install failed")
    def source(name, env=ENV):
        s = SRC[name]; d = W / name
        for i, c in enumerate((["git", "init", "-q", d], ["git", "-C", d, "remote", "add", "origin", s["url"]], *([["git", "-C", d, "config", "remote.origin.promisor", "true"], ["git", "-C", d, "sparse-checkout", "set", *s["sparse"]]] if "sparse" in s else []), ["git", "-C", d, "fetch", "-q", "--depth", "1", *(["--filter=blob:none"] if "sparse" in s else []), "origin", s["commit"]], ["git", "-C", d, "checkout", "-q", "FETCH_HEAD"])):
            if sh(f"{name}-src{i}", c).returncode: raise RuntimeError(f"fetching {name} failed")
        assert subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], text=True, capture_output=True).stdout.strip() == s["commit"]; return d
    kern = {}
    for k, given in (("nanoda", args.nanoda), ("oxilean", args.oxilean)):
        if given: kern[k] = pathlib.Path(given).expanduser().resolve(); continue
        if not shutil.which("cargo"): raise RuntimeError(f"cargo not found; install Rust or pass --{k}")
        d = source(k)
        if sh(f"{k}-build", ["cargo", "build", "--release", "--locked", *SRC[k]["cargo"]], cwd=d, env=dict(ENV, CARGO_INCREMENTAL="0")).returncode: raise RuntimeError(f"building {k} failed, see logs/{k}-build.log")
        shutil.copy(d / "target/release" / SRC[k]["binary"], W / SRC[k]["binary"]); shutil.rmtree(d); kern[k] = W / SRC[k]["binary"]
    record("kernel binaries", "NOTE", {k: sha(v) for k, v in kern.items()})
    if args.lean_bin: lean = pathlib.Path(args.lean_bin) / "lean"
    else:
        T = SRC["lean_toolchain"]; tar = W / "lean.tar.zst"
        download(T["url"], tar)
        if not test("Lean toolchain hash", sha(tar) == T["sha256"]): finish()
        # only what `lean` itself needs: about 1.3 GB instead of 1.8 GB
        code = "import zstandard,tarfile,sys\nskip=('.a','.ilean')\nwith open(sys.argv[1],'rb') as f:\n t=tarfile.open(fileobj=zstandard.ZstdDecompressor().stream_reader(f),mode='r|')\n for m in t:\n  p=m.name.split('/',1)[-1]\n  if p=='bin/lean' or (p.startswith('lib/lean/') and not p.endswith(skip)): t.extract(m,sys.argv[2])\n"
        if sh("lean-unpack", [py, "-c", code, tar, W]).returncode: raise RuntimeError("unpacking Lean failed")
        tar.unlink(); lean = W / "lean-4.21.0-linux/bin/lean"
    test("Lean version", "version 4.21.0" in sh("lean-version", [lean, "--version"]).text)
    z = W / "supplementary_v6.zip"; Z = SRC["supplementary"]
    download(Z["url"], z)
    if not test("Paper 7 archive hash", sha(z) == Z["sha256"]): finish()
    M = W / "mod"; M.mkdir()
    with zipfile.ZipFile(z) as q: (M / "BlackHoleV6.lean").write_bytes(q.read("lean4_v6/BlackHoleV6.lean"))
    ex = source("lean4export")
    if sh("exporter-patch", ["git", "-C", ex, "apply", HERE / "lean/lean4export-4.21.patch"]).returncode: raise RuntimeError("exporter patch does not apply")
except SystemExit: raise
except Exception as e: record("setup", "BLOCKED", repr(e)); finish()
sh("environment", [py, "-c", "import numpy,scipy,sys,platform;print(sys.version,numpy.__version__,scipy.__version__,platform.machine())"]); sh("rustc", ["rustc", "-Vv"]) if shutil.which("rustc") else None

# ---- the candidate: scope of the change
C = W / "candidate"; K = SRC["candidate"]; url = args.candidate_url or K["url"]
for i, c in enumerate((["git", "init", "-q", C], ["git", "-C", C, "sparse-checkout", "set", "lean", ".github", "src", "tests"], ["git", "-C", C, "fetch", "-q", "--depth", "2", "--filter=blob:none", url, K["commit"]], ["git", "-C", C, "remote", "add", "origin", url], ["git", "-C", C, "config", "remote.origin.promisor", "true"], ["git", "-C", C, "checkout", "-q", "FETCH_HEAD"])):
    if sh(f"candidate{i}", c).returncode: record("candidate fetch", "BLOCKED", f"see logs/candidate{i}.log"); finish()
g = lambda *a: subprocess.run(["git", "-C", C, *a], text=True, capture_output=True).stdout.strip()
test("candidate is one commit on the upstream pin", g("rev-parse", "HEAD") == K["commit"] and g("rev-parse", "HEAD^") == K["upstream_pin"], f"{K['commit'][:12]} on {K['upstream_pin'][:12]}")
test("commit author is Dan Hawkley, with Claude credited", f"{g('log', '-1', '--format=%an <%ae>')}" == K["author"] and f"Co-Authored-By: {K['co_author']}" in g("log", "-1", "--format=%B") and "AI assistance: Claude" in g("log", "-1", "--format=%B"), g("log", "-1", "--format=%an <%ae>"))
ch = dict(reversed(l.split("\t")) for l in g("diff", "--name-status", "--no-renames", "HEAD^", "HEAD").splitlines()); test("candidate touches only the registered files", ch == K["changes"], ch)
test("existing proof files are byte-identical", all(g("rev-parse", f"HEAD:lean/{f}") == g("rev-parse", f"HEAD^:lean/{f}") != "" for f in ("XorBoundaryProof.lean", "WerracleProofV3.lean", "lean-toolchain", ".gitattributes")))
F = C / "lean/PublishedCircuitUnitarity.lean"; test("contributed file matches its registered hash", sha(F) == K["file_sha256"])
H, code = F.read_text().split("-/", 1); test("everything after the header comment equals the previously accepted file", hashlib.sha256(code.encode()).hexdigest() == K["code_after_header_sha256"])
flat = " ".join(H.split()); test("header states the corrected normalization, old claim removed", "The factor 1/√S need not belong to Z[i], so normalization is interpreted outside the formal Gaussian-integer model." in flat and "√S lies outside" not in flat)
test("file header states licence, AI assistance, even scope and normalization", all(x in H for x in ("SPDX-License-Identifier: CC-BY-4.0", "Dan Hawkley", "AI assistance", "even number of qubits n = 2m", "NORMALIZATION.", "ASSUMPTIONS.", "The register size is even")))

# ---- Lean: compile, audit, export, replay
L = dict(ENV, LEAN_PATH=f"{M}:{ex}", PATH=f"{lean.parent}:{ENV['PATH']}"); shutil.copy(F, M); [shutil.copy(HERE / f"lean/{x}.lean", M) for x in ("Bridge", "Refutations")]; STD = {"propext", "Classical.choice", "Quot.sound"}
if not test("ported exporter compiles", sh("exporter", [lean, "-o", ex / "Export.olean", ex / "Export.lean"], cwd=ex, env=L).returncode == 0): finish()
# upstream's own CI, step by step, from the candidate's workflow file
code = "import yaml,json,sys;print(json.dumps([[s['name'],s['run'],s.get('working-directory','.')] for s in yaml.safe_load(open(sys.argv[1]))['jobs']['verify-lean4']['steps'] if 'run' in s]))"
p = sh("ci-steps", [py, "-c", code, C / ".github/workflows/lean4-verify.yml"]); steps = json.loads(p.text) if p.returncode == 0 else []; test("upstream workflow read, new step present", any("PublishedCircuitUnitarity" in x[1] for x in steps), f"{len(steps)} steps")
for i, (nm, run, wd) in enumerate(steps):
    if "elan" in run: record(f"upstream CI: {nm}", "NOTE", "replaced by the pinned Lean 4.21.0 binaries"); continue
    test(f"upstream CI: {nm}", sh(f"ci-{i}", ["bash", "-e", "-c", run], cwd=C / wd, env=L).returncode == 0)
# the pull-request checklist, on the base and on the candidate
def checklist(d, tag):
    out = {}
    for n, c in (("pytest tests/", ["-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/"]), ("src.fractal_neuron", ["-m", "src.fractal_neuron"]), ("src.fractal_neuron, second run", ["-m", "src.fractal_neuron"]), ("src.xor_composite_network", ["-m", "src.xor_composite_network"]),
                 ("CI flake8", ["-m", "flake8", "src/", "--count", "--select=E9,F63,F7,F82"]), ("CI unittest", ["-m", "unittest", "discover", "tests", "-v"])):
        p = sh(f"checklist-{tag}-{len(out)}", [py, "-B", *c], cwd=d, env=dict(ENV, MPLBACKEND="Agg")); out[n] = (p.returncode, p.text.replace(str(d), "."))
    return out
Bd = W / "base"; sh("base-worktree", ["git", "-C", C, "worktree", "add", "-q", "--detach", Bd, "HEAD^"]); base, cand = checklist(Bd, "base"), checklist(C, "candidate"); XOR = "XOR Kapısı %100"
test("PR checklist: pytest passes", cand["pytest tests/"][0] == 0 and " passed" in cand["pytest tests/"][1] and "failed" not in cand["pytest tests/"][1], cand["pytest tests/"][1].strip().splitlines()[-1:])
test("PR checklist: core synthesis exits 0 and solves NAND and NOR", cand["src.fractal_neuron"][0] == 0 and all(f"{x} Kapısı %100" in cand["src.fractal_neuron"][1] for x in ("NAND", "NOR")))
record("core synthesis XOR search", "NOTE", f"solution reported: base {XOR in base['src.fractal_neuron'][1]}, candidate {XOR in cand['src.fractal_neuron'][1]}")
test("PR checklist: core synthesis output equals the base, and repeats", cand["src.fractal_neuron"] == base["src.fractal_neuron"] == cand["src.fractal_neuron, second run"])
test("PR checklist: XOR composite network solves XOR, same as the base", cand["src.xor_composite_network"] == base["src.xor_composite_network"] and cand["src.xor_composite_network"][0] == 0 and cand["src.xor_composite_network"][1].count("[BAŞARILI]") == 4)
test("PR checklist: src/ and tests/ are byte-identical to the base", all(g("rev-parse", f"HEAD:{x}") == g("rev-parse", f"HEAD^:{x}") != "" for x in ("src", "tests")))
test("upstream general CI: flake8 and unittest", cand["CI flake8"][0] == 0 and cand["CI unittest"][0] == 0)
def nanoda(name, f):
    c = W / f"{name}.nanoda.json"; c.write_text(json.dumps({"export_file_path": str(f), "use_stdin": False, "num_threads": 2, "stack_size_bytes": 1 << 29, "permitted_axioms": sorted(STD), "unpermitted_axiom_hard_error": True, "nat_extension": True, "string_extension": True, "print_success_message": True})); p = sh(f"nanoda-{name}", [kern["nanoda"], c])
    m = re.search(r"Checked (\d+) declarations with no typechecker errors", p.text); return p.returncode == 0 and m is not None, int(m[1]) if m else 0, p.text
def oxilean(name, f):
    j = W / f"{name}.oxi.json"; p = sh(f"oxilean-{name}", [kern["oxilean"], "--limits", "corpus", "--quiet", "--no-color", "--json-full", "--json", j, f]); return p.returncode, json.loads(j.read_text()) if j.exists() else {}
def export(mod, names, f): return sh(f"export-{mod}", [lean, "--run", ex / "Main.lean", mod, "--", *names], env=L, out=f).returncode == 0
for mod, key in (("BlackHoleV6", "BlackHoleV6"), ("PublishedCircuitUnitarity", "PublishedCircuitUnitarity"), ("Bridge", "Bridge"), ("Refutations", "Refutations")):
    reg = AX[key]; p = sh(f"compile-{mod}", [lean, "-o", M / f"{mod}.olean", M / f"{mod}.lean"], cwd=M, env=L)
    if not test(f"{mod} compiles without warnings", p.returncode == 0 and "warning" not in p.text): continue
    q = W / f"{mod}Axioms.lean"; q.write_text(f"import {mod}\n" + "".join(f"#print axioms {t}\n" for t in reg)); prob = axiom_audit(sh(f"axioms-{mod}", [lean, q], env=L).text, reg)
    test(f"{mod}: axioms equal the registered set for all {len(reg)} theorems", not prob, prob or "")
    f = W / f"{mod}.ndjson"; ok = export(mod, reg, f); ax = export_axioms(f) if ok else ["export failed"]; test(f"{mod}: export declares only standard axioms", ok and set(ax) <= STD, ax)
    p = sh(f"roundtrip-{mod}", [lean, "--run", HERE / "lean/RoundTrip.lean", mod, f], env=L); test(f"{mod}: export equals Lean's own terms", p.returncode == 0, p.text.strip().splitlines()[-1:])
    thms, decls = export_counts(f) if ok else (set(), 0); test(f"{mod}: export contains every registered theorem", set(reg) <= thms, f"{len(thms)} theorems, {decls} declarations")
    ok, n, t = nanoda(mod, f); test(f"{mod}: Nanoda accepts every exported declaration", ok and n == decls > 0, f"{n} of {decls} declarations")
    rc, j = oxilean(mod, f); tot = j.get("totals", {}); blob = json.dumps(j); test(f"{mod}: OxiLean accepts, every theorem listed", rc == 0 and tot.get("rejected") == 0 and tot.get("unsupported") == 0 and all(json.dumps(x) in blob for x in reg), {k: tot.get(k) for k in ("verified", "unsupported", "rejected")})
    (OUT / "results" / f"{mod}.replay.json").write_text(json.dumps({"export_sha256": sha(f), "export_bytes": f.stat().st_size, "nanoda_declarations": n, "oxilean_totals": tot, "axioms": ax}, indent=1))
# controls
p = sh("audit-controls", [lean, B / "lean/AuditControls.lean"]); lines = {re.match(r"'([^']+)'", l)[1]: l for l in p.text.splitlines() if l.startswith("'Controls.")}
new = {k: bool(axiom_audit(l, {k: []})) for k, l in lines.items()}; test("control: axiom audit rejects 6 bad theorems and accepts the honest one", len(new) == 7 and all(b == (k != "Controls.honest") for k, b in new.items()), new)
f = W / "PublishedCircuitUnitarity.ndjson"
if f.exists() and export_counts(f)[1] > 1:
    # give the main theorem the statement of another theorem, keeping its proof
    X = f.read_text().splitlines(); nm, at = {0: ""}, {}
    for k, l in enumerate(X):
        o = json.loads(l)
        if "in" in o: v = o.get("str") or o["num"]; nm[o["in"]] = f"{nm[v['pre']]}.{v.get('str', v.get('i'))}".lstrip(".")
        elif "thm" in o: at[nm[o["thm"]["name"]]] = k
    ka, kb = at["PublishedCircuit.published_circuit_unitary"], at["PublishedCircuit.published_scale_pos"]; a, b = json.loads(X[ka]), json.loads(X[kb]); a["thm"]["type"] = b["thm"]["type"]; X[ka] = json.dumps(a); g = W / "tampered.ndjson"; g.write_text("\n".join(X) + "\n")
    test("control: Nanoda rejects a wrong statement on the main theorem", (lambda r: not r[0] and "def_eq" in r[2])(nanoda("tampered", g))); rc, j = oxilean("tampered", g); test("control: OxiLean rejects exactly that declaration", rc == 1 and j["totals"]["rejected"] == 1); test("control: round trip detects the swap", sh("roundtrip-tampered", [lean, "--run", HERE / "lean/RoundTrip.lean", "PublishedCircuitUnitarity", g], env=L).returncode == 1)
shutil.copy(B / "lean/AuditControls.lean", M); sh("compile-controls", [lean, "-o", M / "AuditControls.olean", M / "AuditControls.lean"], cwd=M, env=L); g = W / "hidden.ndjson"
if test("control export written", export("AuditControls", ["Controls.uses_hidden"], g)):
    test("control: export scan finds the hidden axiom", "Controls.hidden" in export_axioms(g)); r = nanoda("hidden", g); test("control: Nanoda refuses the hidden axiom", not r[0] and "xiom" in r[2]); rc, j = oxilean("hidden", g); record("OxiLean on the hidden-axiom export", "NOTE", f"exit {rc}, {j.get('totals')}: plain replay checks proofs and leaves axiom policy to the audit")
(W / "empty.ndjson").write_text((f.read_text().splitlines() or [""])[0] + "\n" if f.exists() else ""); r = nanoda("empty", W / "empty.ndjson"); test("control: an empty export passes Nanoda and is rejected by the declaration count", not (r[1] == export_counts(W / "empty.ndjson")[1] > 0), f"Nanoda ok={r[0]}, {r[1]} declarations")
# mutants of the contributed file: Lean must fail, and the damage must reach the named theorem
t = F.read_text(); T5, T7 = "published_scale", "published_circuit_unitary"
for i, (x, y, why, hit) in enumerate((
    ("(2 * m)) L * 2 ^ (L * m)", "(2 * m)) L * 2 ^ (L * m + 1)", "normalization: one extra factor 2", T7),
    ("(2 * m)) L * 2 ^ (L * m)", "(2 * m)) L", "normalization: R factors left out", T7),
    ("Unitary2 (g.D * g.D) g.rotation", "Unitary2 g.D g.rotation", "gate scale D in place of D squared", "rotation_unitary"),
    ("theorem R_int_unitary : Unitary4 2 R_int", "theorem R_int_unitary : Unitary4 1 R_int", "gate scale 1 for the unnormalized R", "R_int_unitary"),
    ("| g :: C => g.scale * circuitScale C", "| g :: C => g.scale + circuitScale C", "composition: scales added", "circuit_preserves_inner"),
    ("| g :: C => g.scale * circuitScale C", "| _ :: C => circuitScale C", "composition: a gate skipped", "circuit_preserves_inner"),
    ("(2 * k.val + 1 + l % 2) % (2 * m), Nat", "(2 * k.val + l % 2) % (2 * m), Nat", "composition: R on one qubit twice", T7))):
    assert t.count(x) == 1, x; m = W / f"mutant{i}.lean"; m.write_text(t.replace(x, y)); p = sh(f"mutant{i}", [lean, m]); a = re.search(rf"'PublishedCircuit\.{hit}' depends on axioms: \[([^\]]*)\]", p.text)
    test(f"control: Lean rejects a mutant ({why})", p.returncode != 0 and "error" in p.text and (a is None or "sorryAx" in a[1]), f"{hit}: {a[1] if a else 'undefined'}")
p = sh("evaluate", [py, "-B", HERE / "scripts/evaluate.py", lean, M, W, "5", "16"]); test("Lean circuit equals the published simulation (n = 10, depth 16, seed 0)", p.returncode == 0, p.text.strip()[-260:])
finish()
