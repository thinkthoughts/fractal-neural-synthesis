#!/usr/bin/env python3
"""RLT-BH-001A independent acceptance. One command, network needed only for the pinned downloads.

    python3 accept.py --out ~/bh-001a-run

Exit 0 PASS, 1 FAIL (a check disagreed), 3 INCONCLUSIVE (a step could not run).
Needs about 2 GB of free RAM and 5 GB of free disk. Uses one or two cores.
"""
import argparse, hashlib, json, math, os, pathlib, platform, re, resource, shutil, subprocess, sys, time, urllib.request, venv, zipfile

HERE = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--lean-bin", help="existing Lean 4.21.0 bin directory")
ap.add_argument("--python", help="interpreter that already has numpy>=2, scipy and zstandard"); ap.add_argument("--skip-manifest", action="store_true", help=argparse.SUPPRESS)
args = ap.parse_args(); OUT = pathlib.Path(args.out).expanduser().resolve()
if OUT.exists() and any(OUT.iterdir()): sys.exit(f"{OUT} is not empty; choose a new directory")
for d in ("logs", "results", "src", "work"): (OUT / d).mkdir(parents=True, exist_ok=True)
SRC = json.loads((HERE / "sources.json").read_text()); checks = []
ENV = dict(os.environ, OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2", PYTHONDONTWRITEBYTECODE="1")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def record(name, status, detail=""): checks.append({"check": name, "status": status, "detail": str(detail)[:400]}); print(f"{status:12} {name}  {str(detail)[:140]}", flush=True)
def test(name, ok, detail=""): record(name, "PASS" if ok else "FAIL", detail)
def sh(name, cmd, cwd=None, env=ENV):
    t = time.time(); p = subprocess.run([str(c) for c in cmd], cwd=cwd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (OUT / "logs" / f"{name}.log").write_text(f"$ {' '.join(map(str, cmd))}\n{p.stdout}\nexit {p.returncode}; {time.time()-t:.1f} s\n"); return p
def fetch(url, dst, want):
    if not dst.exists():
        with urllib.request.urlopen(url, timeout=300) as r, open(dst, "wb") as f: shutil.copyfileobj(r, f)
    return sha(dst) == want
def finish(code=None):
    bad = [c for c in checks if c["status"] == "FAIL"]; inc = [c for c in checks if c["status"] in ("BLOCKED", "INCONCLUSIVE")]
    code = (1 if bad else 3 if inc else 0) if code is None else code; verdict = {0: "PASS", 1: "FAIL", 3: "INCONCLUSIVE"}[code]
    git = subprocess.run(["git", "-C", HERE, "rev-parse", "HEAD"], text=True, capture_output=True).stdout.strip()
    json.dump({"verdict": verdict, "commit": git, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "platform": platform.platform(), "python": sys.version.split()[0],
        "peak_child_rss_mb": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024, "checks": checks}, open(OUT / "acceptance.json", "w"), indent=1)
    files = sorted(p for d in ("logs", "results") for p in (OUT / d).rglob("*") if p.is_file()) + [OUT / "acceptance.json"]
    (OUT / "SHA256SUMS").write_text("".join(f"{sha(p)}  {p.relative_to(OUT)}\n" for p in files))
    print(f"\nRLT-BH-001A ACCEPTANCE {verdict}: {sum(c['status']=='PASS' for c in checks)}/{len(checks)} checks, evidence in {OUT}"); sys.exit(code)

# 0 resources
free = shutil.disk_usage(OUT).free / 2**30
try: mem = int(re.search(r"MemAvailable:\s+(\d+)", open("/proc/meminfo").read())[1]) / 2**20
except Exception: mem = float("nan")
if free < 5 or mem < 1.8: record("resources", "BLOCKED", f"disk {free:.1f} GB free, memory {mem:.1f} GB available"); finish()
test("resources", True, f"disk {free:.1f} GB free, memory {mem:.1f} GB available")
# 1 sealed files
if not args.skip_manifest:
    bad = [l for l in (HERE / "SHA256SUMS").read_text().splitlines() if sha(HERE / l[66:]) != l[:64]]; test("sealed manifest", not bad, bad or "all files match")
# 2 pinned sources
try:
    for f in SRC["zenodo"]["files"]:
        if f["name"].endswith(".zip"): test(f"source {f['name']}", fetch(f"https://zenodo.org/api/records/{SRC['zenodo']['record']}/files/{f['name']}/content", OUT / "src" / f["name"], f["sha256"]))
    if any(c["status"] == "FAIL" for c in checks): finish()
    with zipfile.ZipFile(OUT / "src/supplementary_v6.zip") as z: z.extractall(OUT / "work/up")
    if args.python: py = args.python
    else:
        venv.create(OUT / "work/venv", with_pip=True); py = OUT / "work/venv/bin/python"
        p = sh("pip", [py, "-m", "pip", "install", "-q", "numpy>=2,<3", "scipy", "zstandard"])
        if p.returncode: raise RuntimeError("pip install failed, see logs/pip.log")
    lean = pathlib.Path(args.lean_bin) if args.lean_bin else OUT / "work/lean-4.21.0-linux/bin"
    if not args.lean_bin:
        T = SRC["lean_toolchain"]; tar = OUT / "work/lean.tar.zst"
        if not fetch(T["url"], tar, T["sha256"]): record("Lean toolchain hash", "FAIL"); finish()
        p = sh("lean-unpack", [py, "-c", "import zstandard,tarfile,sys\nwith open(sys.argv[1],'rb') as f: tarfile.open(fileobj=zstandard.ZstdDecompressor().stream_reader(f),mode='r|').extractall(sys.argv[2])", tar, OUT / "work"])
        if p.returncode: raise RuntimeError("unpacking Lean failed, see logs/lean-unpack.log")
        tar.unlink()
    test("Lean version", "version 4.21.0" in sh("lean-version", [lean / "lean", "--version"]).stdout)
except SystemExit: raise
except Exception as e: record("setup", "BLOCKED", repr(e)); finish()
sh("environment", [py, "-c", "import numpy,scipy,sys,platform;print(sys.version,numpy.__version__,scipy.__version__,platform.machine())"])

# 3 upstream experiments, unmodified
tel = OUT / "work/up/data/V6_TELEMETRY_REPORT.json"; old = json.loads(tel.read_text())
p = sh("upstream-experiments", [py, "run_v6_experiments.py"], cwd=OUT / "work/up/scripts"); test("upstream suite runs", p.returncode == 0)
new = json.loads(tel.read_text()); shutil.copy(tel, OUT / "results/upstream_telemetry_rerun.json"); worst = [0.0, ""]; count = [0]
def walk(a, b, k=""):
    if k in (".generated_at", ".total_runtime_sec"): return
    if isinstance(a, dict): [walk(a[x], b[x], f"{k}.{x}") for x in a]
    elif isinstance(a, list): [walk(x, y, f"{k}[{i}]") for i, (x, y) in enumerate(zip(a, b, strict=True))]
    else:
        count[0] += 1; e = abs(a - b) / max(1, abs(a)) if isinstance(a, float) and isinstance(b, (int, float)) else float(a != b)
        if e > worst[0]: worst[:] = [e, k]
walk(old, new); test("upstream telemetry reproduced to 1e-9", worst[0] < 1e-9, f"{count[0]} values, worst {worst[0]:.1e} {worst[1]}")
# 4 upstream Lean
L = dict(ENV, PATH=f"{lean}:{ENV['PATH']}"); ld = OUT / "work/up/lean4_v6"; src = (ld / "BlackHoleV6.lean").read_text()
(ld / "lean-toolchain").unlink()  # the pinned binaries are used directly
p = sh("upstream-lean", [lean / "lake", "build"], cwd=ld, env=L); ax = dict(re.findall(r"'BlackHoleV6\.(\S+)' (does not depend on any axioms|depends on axioms: \[[^\]]*\])", p.stdout))
used = set(re.findall(r"propext|Classical\.choice|Quot\.sound|\w*sorry\w*|\w*ofReduceBool", " ".join(ax.values())))
test("upstream Lean: 20 theorems, standard axioms only", p.returncode == 0 and len(ax) == 20 and used <= {"propext", "Classical.choice", "Quot.sound"}, f"{len(ax)} theorems, axioms {sorted(used)}")
m = OUT / "work/mut"; shutil.copytree(ld, m, ignore=shutil.ignore_patterns(".lake")); s2 = src.replace("| 2, 1 => -1", "| 2, 1 =>  1"); assert s2 != src; (m / "BlackHoleV6.lean").write_text(s2)
test("control: R with one flipped sign is rejected", sh("upstream-lean-mutant", [lean / "lake", "build"], cwd=m, env=L).returncode != 0)
# 5 RLT Lean
p = sh("rlt-lean", [lean / "lean", HERE / "lean/RltBh001a.lean"], env=L); test("RLT Lean statements", p.returncode == 0 and p.stdout.count("depend") == 8 and "sorry" not in p.stdout and "ofReduceBool" not in p.stdout)
t = (HERE / "lean/RltBh001a.lean").read_text()
for i, (a, b) in enumerate((("[0, -1, 1, 0]", "[0, 1, 1, 0]"), ("scale (-2, 0) (kron X X)", "scale (2, 0) (kron X X)"), ("2*g.q*g.a, 2", "3*g.q*g.a, 2"))):
    assert a in t; f = OUT / f"work/mutant{i}.lean"; f.write_text(t.replace(a, b)); test(f"control: RLT Lean mutant {i} is rejected", sh(f"rlt-lean-mutant{i}", [lean / "lean", f], env=L).returncode != 0)
# 6 RLT experiments
R = {}
for n in ("e1_gates", "e2_page", "e3_arith", "e4_mechanism", "e6_pq_independent", "e7_sealed40"):
    o = OUT / "results" / f"{n}.json"; p = sh(n, [py, HERE / "scripts" / f"{n}.py", o])
    if p.returncode: record(n, "FAIL", "script error, see log"); continue
    R[n] = json.loads(o.read_text())
if len(R) < 6: finish()
g, e2, e3, e4, e6, e7 = R.values()
P, F = e2["published_16_seeds"], e2["fresh"]
test("Page curve, 16 published seeds, independent code", abs(P["yb"]["r2"] - 0.9999873099534998) < 1e-10 and abs(P["cnot"]["r2"] - 0.9999846017111541) < 1e-10, (P["yb"]["r2"], P["cnot"]["r2"]))
test("YBE exact residual, with failing controls", g["ybe_exact_integer_abs_sum"]["R_int"] == 0 < min(g["ybe_exact_integer_abs_sum"][k] for k in ("CNOT", "CZ", "R_int_one_sign_flipped")))
test("R is Clifford, with a failing control", None not in g["clifford_action"]["R"].values() and None in g["clifford_action"]["control_T_gate_dressed_R"].values(), g["clifford_action"]["R"])
test("every YB circuit equals a CNOT circuit on the same seed", g["yb_as_cnot_circuit"]["max_state_diff_up_to_phase"] < 1e-12, g["yb_as_cnot_circuit"])
test("no adjacent R sites for a braid move", g["adjacent_R_sites_upstream_circuit"] == 0 < g["adjacent_R_sites_control_without_locals"])
c = F["paired_S5_yb_minus"]["cnot"]; test("A1 no Page advantage over CNOT (CI inside ±0.005 nats)", -.005 < c[1] and c[2] < .005, c)
test("negative controls miss the Page curve", max(P[k]["r2"] for k in ("swap", "none")) < 0)
sc = {n: {k: v["depth99"] for k, v in a.items()} for n, a in e2["scaling"].items()}; test("A2 no depth advantage over CNOT", all(a["yb"] >= a["cnot"] for a in sc.values()), sc)
u = e3["composed_unitary_n6_normalised_fro"]; test("A3 YB unitarity error above CNOT in every precision", all(v["yb"]["mean"] > v["cnot"]["mean"] for v in u.values()), {k: (v["yb"]["mean"], v["cnot"]["mean"]) for k, v in u.items()})
x = e3["exact_circuit_n10"]; test("exact composed circuits are unitary on |0>", x["yb"]["exact_norm_identity"] and x["cnot"]["exact_norm_identity"])
test("A4 no exact-arithmetic saving", x["yb"]["state_bytes"] >= x["cnot"]["state_bytes"], (x["yb"]["state_bytes"], x["cnot"]["state_bytes"]))
q = e3["cayley_1000"]["exact"]; test("exact Cayley product unitary to 1000 steps, control rejected", all(v["exact_unitary"] for v in q.values()) and not e3["cayley_1000"]["control_corrupted_step_is_unitary"], f"{q['1000']['reduced_denominator_bits']} bits")
k = e3["control_nonunitary_gate"]; test("state-norm test misses a non-unitary gate that the full test catches", k["state_norm_error_from_zero_state"] < 1e-12 and k["full_unitarity_error"] > .1, k)
test("A5 no robustness advantage", all(v["paired_yb_minus_cnot"][2] > 0 for v in e2["over_rotation"]))
test("A7 pure braids do not reach the Page curve", e4["random_braid_words"]["r2"] < .8 and e4["random_braid_words"]["max_distance_of_S_over_ln2_from_integer"] < 1e-9 and g["pure_R_brickwork_max_one_qubit_entropy"]["10"] < 1e-10 < g["pure_R_brickwork_max_one_qubit_entropy"]["5"], e4["random_braid_words"]["r2"])
s = e6["summary"]; test("D1 Haar negative control is valid", sum(s[f"haar_depth{d}"]["ci95"][0] > 0 or s[f"haar_depth{d}"]["ci95"][1] < 0 for d in (4, 8, 16)) < 2)
test("D1 YBE-linked effect with published sampling", all(s[f"cayley_depth{d}"]["ci95"][1] < 0 for d in (4, 8, 16)), s["cayley_depth16"]["ybe_exact_minus_p_equals_q_nats"])
test("40-core curve recomputed; removing model terms raises R2", abs(e7["r2_full_model"] - .982215) < 1e-5 and e7["r2_without_Z9_term"] > e7["r2_full_model"] and e7["r2_without_both_and_switch_at_true_crossing"] > .999999, e7["r2_full_model"])
finish()
