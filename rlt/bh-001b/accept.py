#!/usr/bin/env python3
"""RLT-BH-001B independent acceptance.

    python3 accept.py --out ~/bh-001b-run

Exit 0 PASS, 1 FAIL (a check disagreed), 3 INCONCLUSIVE (a step could not run).
Needs git, a C compiler, cargo, Python 3.10+ with venv, 4 GB of free RAM and 5 GiB of free disk.
Existing kernels can be reused with --nanoda and --oxilean; their digests are recorded.
"""
import argparse, hashlib, json, os, pathlib, platform, re, resource, shutil, subprocess, sys, tarfile, threading, time, urllib.request, venv, zipfile
HERE = pathlib.Path(__file__).resolve().parent; A = HERE.parent / "bh-001a"; sys.path.insert(0, str(HERE / "scripts")); sys.dont_write_bytecode = True
from rules import a5_001a, a5_rule, audit_001a, axiom_audit, export_axioms, export_counts
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True)
for o, h in (("lean-bin", "Lean 4.21.0 bin directory"), ("python", "interpreter with numpy>=2, scipy, zstandard"), ("nanoda", "nanoda_bin built from the pin"), ("oxilean", "oxilean-verify built from the pin")): ap.add_argument("--" + o, help=h)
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
    print(f"\nRLT-BH-001B ACCEPTANCE {v}: {sum(c['status'] == 'PASS' for c in n)}/{len(n)} checks, peak disk {peak[0] / 2**30:.1f} GiB, evidence in {OUT}"); sys.exit(code)
def seal_ok(d): return [l for l in (d / "SHA256SUMS").read_text().splitlines() if not (d / l[66:]).is_file() or sha(d / l[66:]) != l[:64]]

free = shutil.disk_usage(OUT).free / 2**30
if free < 5: record("resources", "BLOCKED", f"{free:.1f} GiB free"); finish()
test("resources", True, f"{free:.1f} GiB free")
test("001B seal", not seal_ok(HERE), seal_ok(HERE) or "all files match")
test("001A folder unchanged", sha(A / "SHA256SUMS") == json.loads((HERE / "ACCEPTANCE-001A.json").read_text())["seal_sha256_of_SHA256SUMS"] and not seal_ok(A))

# ---- B1 rules, no downloads needed
a5 = {"ADVANTAGE": (-.05, -.03, .01), "NO ADVANTAGE": (-.002, .003, .01), "INCONCLUSIVE": (-.05, .02, .01), "NEGLIGIBLE": (-.004, -.001, .01)}
test("A5 rule separates four synthetic outcomes", all(a5_rule(*v) == k for k, v in a5.items()))
test("001A A5 check accepted an undecided case (defect K3 reproduced)", a5_001a(*a5["INCONCLUSIVE"][:2]))
old = json.loads((A / "evidence/results/e2_page.json").read_text())["over_rotation"]; v = {o["sigma"]: a5_rule(o["paired_yb_minus_cnot"][1], o["paired_yb_minus_cnot"][2], .02 * o["cnot"][0]) for o in old}
test("sealed 001A data under the corrected A5 rule", set(v.values()) == {"NO ADVANTAGE"}, v)

# ---- tools
try:
    if args.python: py = args.python
    else:
        venv.create(W / "venv", with_pip=True); py = W / "venv/bin/python"
        if sh("pip", [py, "-m", "pip", "install", "-q", "--no-cache-dir", "numpy>=2,<3", "scipy", "zstandard"]).returncode: raise RuntimeError("pip install failed")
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
        with urllib.request.urlopen(T["url"], timeout=600) as r, open(tar, "wb") as f: shutil.copyfileobj(r, f)
        if not test("Lean toolchain hash", sha(tar) == T["sha256"]): finish()
        # only what `lean` itself needs: about 1.2 GB instead of 1.8 GB
        code = "import zstandard,tarfile,sys\nskip=('.a','.ilean','.private','.server')\nwith open(sys.argv[1],'rb') as f:\n t=tarfile.open(fileobj=zstandard.ZstdDecompressor().stream_reader(f),mode='r|')\n for m in t:\n  p=m.name.split('/',1)[-1]\n  if p=='bin/lean' or (p.startswith('lib/lean/') and not p.endswith(skip)): t.extract(m,sys.argv[2])\n"
        if sh("lean-unpack", [py, "-c", code, tar, W]).returncode: raise RuntimeError("unpacking Lean failed")
        tar.unlink(); lean = W / "lean-4.21.0-linux/bin/lean"
    test("Lean version", "version 4.21.0" in sh("lean-version", [lean, "--version"]).text)
    z = W / "supplementary_v6.zip"; Z = SRC["supplementary"]
    with urllib.request.urlopen(Z["url"], timeout=300) as r, open(z, "wb") as f: shutil.copyfileobj(r, f)
    if not test("Paper 7 archive hash", sha(z) == Z["sha256"]): finish()
    M = W / "mod"; M.mkdir()
    with zipfile.ZipFile(z) as q: (M / "BlackHoleV6.lean").write_bytes(q.read("lean4_v6/BlackHoleV6.lean"))
    ex = source("lean4export")
    if sh("exporter-patch", ["git", "-C", ex, "apply", HERE / "lean/lean4export-4.21.patch"]).returncode: raise RuntimeError("exporter patch does not apply")
except SystemExit: raise
except Exception as e: record("setup", "BLOCKED", repr(e)); finish()
sh("environment", [py, "-c", "import numpy,scipy,sys,platform;print(sys.version,numpy.__version__,scipy.__version__,platform.machine())"]); sh("rustc", ["rustc", "-Vv"]) if shutil.which("rustc") else None

# ---- Lean: compile, audit, export, replay
L = dict(ENV, LEAN_PATH=f"{M}:{ex}", PATH=f"{lean.parent}:{ENV['PATH']}"); shutil.copy(A / "lean/RltBh001a.lean", M); shutil.copy(HERE / "lean/RltBh001b.lean", M); STD = {"propext", "Classical.choice", "Quot.sound"}
if not test("ported exporter compiles", sh("exporter", [lean, "-o", ex / "Export.olean", ex / "Export.lean"], cwd=ex, env=L).returncode == 0): finish()
def nanoda(name, f):
    c = W / f"{name}.nanoda.json"; c.write_text(json.dumps({"export_file_path": str(f), "use_stdin": False, "num_threads": 2, "stack_size_bytes": 1 << 29, "permitted_axioms": sorted(STD), "unpermitted_axiom_hard_error": True, "nat_extension": True, "string_extension": True, "print_success_message": True})); p = sh(f"nanoda-{name}", [kern["nanoda"], c])
    m = re.search(r"Checked (\d+) declarations with no typechecker errors", p.text); return p.returncode == 0 and m is not None, int(m[1]) if m else 0, p.text
def oxilean(name, f):
    j = W / f"{name}.oxi.json"; p = sh(f"oxilean-{name}", [kern["oxilean"], "--limits", "corpus", "--quiet", "--no-color", "--json-full", "--json", j, f]); return p.returncode, json.loads(j.read_text()) if j.exists() else {}
def export(mod, names, f): return sh(f"export-{mod}", [lean, "--run", ex / "Main.lean", mod, "--", *names], env=L, out=f).returncode == 0
for mod, key in (("BlackHoleV6", "upstream"), ("RltBh001a", "rlt_001a"), ("RltBh001b", "rlt_001b")):
    reg = AX[key]; p = sh(f"compile-{mod}", [lean, "-o", M / f"{mod}.olean", M / f"{mod}.lean"], cwd=M, env=L)
    if not test(f"{mod} compiles", p.returncode == 0): continue
    q = W / f"{mod}Axioms.lean"; q.write_text(f"import {mod}\n" + "".join(f"#print axioms {t}\n" for t in reg)); prob = axiom_audit(sh(f"axioms-{mod}", [lean, q], env=L).text, reg)
    test(f"{mod}: axioms equal the registered set for all {len(reg)} theorems", not prob, prob or "")
    f = W / f"{mod}.ndjson"; ok = export(mod, reg, f); ax = export_axioms(f) if ok else ["export failed"]; test(f"{mod}: export declares only standard axioms", ok and set(ax) <= STD, ax)
    p = sh(f"roundtrip-{mod}", [lean, "--run", HERE / "lean/RoundTrip.lean", mod, f], env=L); test(f"{mod}: export equals Lean's own terms", p.returncode == 0, p.text.strip().splitlines()[-1:])
    thms, decls = export_counts(f) if ok else (set(), 0); test(f"{mod}: export contains every registered theorem", set(reg) <= thms, f"{len(thms)} theorems, {decls} declarations")
    ok, n, t = nanoda(mod, f); test(f"{mod}: Nanoda accepts every exported declaration", ok and n == decls > 0, f"{n} of {decls} declarations")
    rc, j = oxilean(mod, f); tot = j.get("totals", {}); blob = json.dumps(j); test(f"{mod}: OxiLean accepts, every theorem listed", rc == 0 and tot.get("rejected") == 0 and tot.get("unsupported") == 0 and all(json.dumps(x) in blob for x in reg), {k: tot.get(k) for k in ("verified", "unsupported", "rejected")})
    (OUT / "results" / f"{mod}.replay.json").write_text(json.dumps({"export_sha256": sha(f), "export_bytes": f.stat().st_size, "nanoda_declarations": n, "oxilean_totals": tot, "axioms": ax}, indent=1))
# controls
p = sh("audit-controls", [lean, HERE / "lean/AuditControls.lean"]); lines = {re.match(r"'([^']+)'", l)[1]: l for l in p.text.splitlines() if l.startswith("'Controls.")}
new = {k: bool(axiom_audit(l, {k: []})) for k, l in lines.items()}; test("axiom audit rejects 6 bad theorems and accepts the honest one", len(new) == 7 and all(b == (k != "Controls.honest") for k, b in new.items()), new)
o = [k for k, l in lines.items() if audit_001a(l, 1) and k in ("Controls.uses_hidden", "Controls.uses_lookalike_namespace", "Controls.uses_lookalike_suffix")]; test("001A audit accepted unknown axioms (defect K1 reproduced)", len(o) == 3, o)
test("axiom audit rejects a missing theorem", bool(axiom_audit("", {"T.gone": []})))
f = W / "BlackHoleV6.ndjson"
if f.exists() and export_counts(f)[1] > 1:
    X = f.read_text().splitlines(); th = [i for i, l in enumerate(X) if '"thm"' in l]; a, b = json.loads(X[th[-1]]), json.loads(X[th[-2]]); a["thm"]["type"] = b["thm"]["type"]; X[th[-1]] = json.dumps(a); g = W / "tampered.ndjson"; g.write_text("\n".join(X) + "\n")
    test("control: Nanoda rejects a swapped statement", (lambda r: not r[0] and "def_eq" in r[2])(nanoda("tampered", g))); rc, j = oxilean("tampered", g); test("control: OxiLean rejects exactly one declaration", rc == 1 and j["totals"]["rejected"] == 1); test("control: round trip detects the swap", sh("roundtrip-tampered", [lean, "--run", HERE / "lean/RoundTrip.lean", "BlackHoleV6", g], env=L).returncode == 1)
shutil.copy(HERE / "lean/AuditControls.lean", M); sh("compile-controls", [lean, "-o", M / "AuditControls.olean", M / "AuditControls.lean"], cwd=M, env=L); g = W / "hidden.ndjson"
if test("control export written", export("AuditControls", ["Controls.uses_hidden"], g)):
    test("control: export scan finds the hidden axiom", "Controls.hidden" in export_axioms(g)); r = nanoda("hidden", g); test("control: Nanoda refuses the hidden axiom", not r[0] and "xiom" in r[2]); rc, j = oxilean("hidden", g); record("OxiLean on the hidden-axiom export", "NOTE", f"exit {rc}, {j.get('totals')}: plain replay checks proofs and leaves axiom policy to the audit")
(W / "empty.ndjson").write_text((f.read_text().splitlines() or [""])[0] + "\n" if f.exists() else ""); r = nanoda("empty", W / "empty.ndjson"); test("control: an empty export passes Nanoda and is rejected by the declaration count", not (r[1] == export_counts(W / "empty.ndjson")[1] > 0), f"Nanoda ok={r[0]}, {r[1]} declarations")
# mutants of the 001B Lean file
t = (HERE / "lean/RltBh001b.lean").read_text()
for i, (x, y, why) in enumerate((("smul (2, 2) (run (ybGate i j) ψ)", "smul (2, -2) (run (ybGate i j) ψ)", "wrong scalar in the local equivalence"), ("theorem Rm_unit : Unit4 2 Rm", "theorem Rm_unit : Unit4 3 Rm", "wrong gate scale"), ("YBE (rot 1 1 p q) ↔ p ≠ q", "YBE (rot 1 1 p q) ↔ p = q", "wrong braid criterion"))):
    assert t.count(x) == 1; m = W / f"mutant{i}.lean"; m.write_text(t.replace(x, y)); p = sh(f"mutant{i}", [lean, m]); test(f"control: Lean rejects a mutant ({why})", p.returncode != 0 and "error" in p.text)
p = sh("correspond", [py, "-B", HERE / "scripts/correspond.py", lean, M, W / "Correspond.lean"]); test("Lean circuit equals the simulated circuit (n = 4, published seed 0)", p.returncode == 0, p.text.strip()[-120:])

# ---- B3
p = sh("b3", [py, "-B", HERE / "scripts/b3.py", OUT / "results/b3.json"])
if test("B3 study runs", p.returncode == 0):
    new, ref = (json.loads(x.read_text()) for x in (OUT / "results/b3.json", HERE / "evidence/results/b3.json")); keys = [k for k in ref if re.fullmatch(r"H\dc?", k)]
    test("B3 verdicts equal the sealed ones", all(new[k] == ref[k] for k in keys) and all(new["A5"][s]["verdict"] == ref["A5"][s]["verdict"] for s in ref["A5"]), {k: new[k] for k in keys})
    worst = [0, ""]
    def cmp(a, b, k=""):
        if k.startswith((".runtime", ".H8_data", ".kernel")): return
        if isinstance(a, dict): [cmp(a[x], b[x], f"{k}.{x}") for x in a]
        elif isinstance(a, list): [cmp(x, y, f"{k}[{i}]") for i, (x, y) in enumerate(zip(a, b, strict=True))]
        elif isinstance(a, float) and abs(a - b) > worst[0]: worst[:] = [abs(a - b), k]
    cmp(ref, new); test("B3 numbers equal the sealed ones to 1e-6", worst[0] < 1e-6, worst); test("C kernel equals the 001A numpy code", new["kernel_vs_numpy_max_abs"] < 1e-13, new["kernel_vs_numpy_max_abs"])
finish()
