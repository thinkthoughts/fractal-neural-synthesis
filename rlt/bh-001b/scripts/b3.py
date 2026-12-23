"""RLT-BH-001B part B3 and corrected A5. Implements REGISTRATION.md. Usage: b3.py OUT.json"""
import ctypes, json, math, os, pathlib, subprocess, sys, tempfile, time
import numpy as np
from scipy.optimize import least_squares
from scipy.stats import t as student
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent.parent / "bh-001a/scripts"))
from bhlib import *   # sealed 001A library, unchanged
from rules import a5_rule
LABEL = "RLT-BH-001B"; T0 = time.time(); out = {}
tmp = tempfile.TemporaryDirectory(); so = os.path.join(tmp.name, "sv.so")
subprocess.run(["cc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", str(HERE / "sv.c"), "-o", so], check=True); C = ctypes.CDLL(so)
ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def evolve(L, G, n, depth):
    L = np.ascontiguousarray(L, complex); G = np.ascontiguousarray(G, complex); st = np.zeros((len(L), 1 << n), complex); st[:, 0] = 1
    C.evolve(n, len(L), L.shape[1], 0, depth, ptr(L), ptr(G), ptr(st)); return st
def S(L, G, n, depth): return entropy(evolve(L, G, n, depth), n // 2, n)
def isotropic(sd, depth, n, mu):
    U = np.empty((len(sd), depth, n, 2, 2), complex)
    for b, s in enumerate(sd):
        q = rng_of(s, b"isotropic").standard_normal((depth, n, 4)); q[..., 0] += mu; q /= np.linalg.norm(q, axis=-1, keepdims=True); w, x, y, z = np.moveaxis(q, -1, 0)
        U[b, ..., 0, 0], U[b, ..., 0, 1], U[b, ..., 1, 0], U[b, ..., 1, 1] = w - 1j*z, -y - 1j*x, y - 1j*x, w + 1j*z
    return U
published = locals_for; haar = lambda sd, d, n: isotropic(sd, d, n, 0.0)
SIG = np.array([X, Y, Z]); r = np.random.default_rng(20261223)
unit = lambda: (lambda v: v / np.linalg.norm(v))(r.standard_normal(3))
dots = lambda p: np.tensordot(p, SIG, 1)
def G(p, q, t=math.pi / 4): return math.cos(t) * np.eye(4) + 1j * math.sin(t) * np.kron(dots(p), dots(q))
def rot3(u): return np.array([[np.trace(SIG[a] @ u @ SIG[b] @ u.conj().T).real / 2 for b in range(3)] for a in range(3)])
def kappa(p, q, u, v): return float(((rot3(v) @ q @ p) ** 2 + (rot3(u) @ p @ q) ** 2) / 2)
def perp(p): q = np.cross(p, unit()); return q / np.linalg.norm(q)
def su2_axis(ax, ang): return math.cos(ang / 2) * np.eye(2) - 1j * math.sin(ang / 2) * dots(ax)
def su2_map(a, b):
    """Random SU(2) element whose rotation sends unit vector a to b."""
    ax = np.cross(a, b); s, c = np.linalg.norm(ax), a @ b
    base = su2_axis(ax / s, math.atan2(s, c)) if s > 1e-9 else (np.eye(2) if c > 0 else su2_axis(perp(a), math.pi))
    return base @ su2_axis(a, r.uniform(0, 2 * math.pi))
def group_gate(kind):
    p = unit()
    if kind == "A": q = perp(p); return G(p, q), float(p @ q) ** 2
    if kind == "C": return G(p, p), 1.0
    while True:   # B: YBE broken, kappa = 0
        q = unit(); u, v = su2_map(p, perp(q)), su2_map(q, perp(p)); g = np.kron(u, v) @ G(p, q)
        if ybe_residual(g) > 1: return g, kappa(p, q, u, v)
batch = [0]
def fresh(k):
    batch[0] += 1; return [seed(f"{LABEL}-{batch[0]}", i) for i in range(k)]
def welch(a, b, level=.99):
    a, b = np.asarray(a), np.asarray(b); va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b); se = math.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1)); h = student.ppf((1 + level) / 2, df) * se; d = a.mean() - b.mean(); return [float(d), float(d - h), float(d + h)]
def say(*a): print(*a, f"[{time.time() - T0:.0f}s]", flush=True)

# numerical cross-check of the C kernel against the sealed 001A numpy code
L = published(fresh(4), 10, 10); out["kernel_vs_numpy_max_abs"] = float(np.abs(evolve(L, DRESSED, 10, 10) - run(L, DRESSED, 10, 10)).max())

# H1, H1c, H2
NS, K, B = (6, 8, 10, 12, 14), 24, 64; h12 = {}
for n in NS:
    val = {(s, k): [] for s in ("published", "haar") for k in "ABC"}; info = {k: [] for k in "ABC"}
    for k in "ABC":
        for _ in range(K):
            g, kp = group_gate(k); info[k].append([ybe_residual(g), kp])
            for nm, smp in (("published", published), ("haar", haar)): val[nm, k].append(float(S(smp(fresh(B), n, n), g, n, n).mean()))
    row = {"page": page(n // 2, n), "ybe_residual_range": {k: [min(x[0] for x in v), max(x[0] for x in v)] for k, v in info.items()}, "kappa_range": {k: [min(x[1] for x in v), max(x[1] for x in v)] for k, v in info.items()}}
    for nm in ("published", "haar"):
        a, b, c = (np.array(val[nm, k]) for k in "ABC"); row[nm] = {"means": {k: float(np.mean(val[nm, k])) for k in "ABC"}, "A_minus_C": welch(a, c), "A_minus_B": welch(a, b), "values": {k: val[nm, k] for k in "ABC"}}
    gap = row["published"]["A_minus_C"][0]; row["haar_gap_over_published_gap"] = [v / gap for v in row["haar"]["A_minus_C"]]
    a, b, c = (np.array(val["published", k]) for k in "ABC"); bs = [((x := a[r.integers(0, K, K)].mean()) - b[r.integers(0, K, K)].mean()) / (x - c[r.integers(0, K, K)].mean()) for _ in range(10000)]
    row["ratio_AB_over_AC"] = [float(row["published"]["A_minus_B"][0] / gap)] + [float(v) for v in np.percentile(bs, [.5, 99.5])]
    h12[n] = row; say("H1/H2 n", n, row["published"]["means"], row["published"]["A_minus_C"], "haar", row["haar_gap_over_published_gap"], "ratio", row["ratio_AB_over_AC"])
out["H1_H2"] = h12
v = [x["published"]["A_minus_C"][1] > 0 for x in h12.values()]; out["H1"] = "CONFIRMED" if all(v) else "NOT CONFIRMED"
out["H1c"] = "VALID" if all(-.1 < x["haar_gap_over_published_gap"][1] and x["haar_gap_over_published_gap"][2] < .1 for x in h12.values()) else "NOT VALID"
q = [x["ratio_AB_over_AC"] for x in h12.values()]; out["H2"] = "YBE ADDS NOTHING" if all(-.1 < x[1] and x[2] < .1 for x in q) else "YBE MATTERS" if any(x[1] > .1 for x in q) else "INCONCLUSIVE"

# H3
n = 10; h3 = {}
for f in (.15, .20, .30):
    e = {0: [], 1: []}; res = []
    for k in (0, 1):
        for _ in range(K):
            p = unit(); g = G(p, p if k else perp(p), f * math.pi); res.append(ybe_residual(g)); e[k].append(float(S(published(fresh(B), n, n), g, n, n).mean()))
    h3[f] = {"min_ybe_residual": min(res), "means": [float(np.mean(e[0])), float(np.mean(e[1]))], "gap": welch(e[0], e[1])}
out["H3_data"] = h3; out["H3"] = "NOT NEEDED" if all(x["gap"][1] > 0 and x["min_ybe_residual"] > 1e-6 for x in h3.values()) else "INCONCLUSIVE"; say("H3", h3)

# H4
rows = []
for _ in range(150):
    p, q_ = unit(), unit(); u, v_ = haar_u(r, 2), haar_u(r, 2); g = np.kron(u, v_) @ G(p, q_); rows.append([kappa(p, q_, u, v_), ybe_residual(g), float(S(published(fresh(B), n, n), g, n, n).mean())])
a = np.array(rows); r2 = lambda cols: (lambda A: 1 - ((a[:, 2] - A @ np.linalg.lstsq(A, a[:, 2], rcond=None)[0]) ** 2).sum() / ((a[:, 2] - a[:, 2].mean()) ** 2).sum())(np.column_stack([np.ones(len(a))] + [a[:, c] for c in cols]))
out["H4_data"] = {"r2_kappa": float(r2([0])), "r2_residual": float(r2([1])), "r2_both": float(r2([0, 1])), "rows": rows}
out["H4"] = "KAPPA IS THE PREDICTOR" if r2([0]) >= .9 and r2([0, 1]) - r2([0]) < .02 else "NOT ESTABLISHED"; say("H4", r2([0]), r2([1]), r2([0, 1]))

# H5
h5 = {}
for mu in (0., .5, 1., 1.5, 2., 3.):
    e = {k: [] for k in "AC"}; q0 = []
    for k in "AC":
        for _ in range(K):
            Lm = isotropic(fresh(B), n, n, mu); q0.append(float((np.trace(Lm, axis1=-2, axis2=-1).real ** 2 / 4).mean())); e[k].append(float(S(Lm, group_gate(k)[0], n, n).mean()))
    h5[mu] = {"mean_q0_squared": float(np.mean(q0)), "means": [float(np.mean(e["A"])), float(np.mean(e["C"]))], "gap": welch(e["A"], e["C"])}
g5 = [h5[m]["gap"] for m in h5]; big = max(x[0] for x in g5)
out["H5_data"] = h5; out["H5"] = "CONDITIONAL" if max(abs(g5[0][1]), abs(g5[0][2])) < .1 * big and all(x[0] < y[0] for x, y in zip(g5[:4], g5[1:5])) else "NOT ESTABLISHED"; say("H5", {m: x["gap"] for m, x in h5.items()})

# H6
h6 = {}
for m in (8, 10, 12):
    c, d = [], []; rc, rd = [], []
    for _ in range(40):
        u, v_ = haar_u(r, 2), haar_u(r, 2); uu = np.kron(u, u); g1, g2 = uu @ ISWAP @ uu.conj().T, np.kron(u, v_) @ ISWAP; rc.append(ybe_residual(g1)); rd.append(ybe_residual(g2))
        c.append(float(S(published(fresh(B), 4, m), g1, m, 4).mean())); d.append(float(S(published(fresh(B), 4, m), g2, m, 4).mean()))
    w = welch(c, d); axis = float(S(published(fresh(512), 4, m), ISWAP, m, 4).mean())
    h6[m] = {"max_residual_conjugates": max(rc), "min_residual_dressings": min(rd), "means": [float(np.mean(c)), float(np.mean(d))], "sd": [float(np.std(c, ddof=1)), float(np.std(d, ddof=1))], "conjugates_minus_dressings": w, "axis_aligned_iSWAP": axis, "verdict": "FASTER" if w[1] > 0 else "SLOWER" if w[2] < 0 else "INCONCLUSIVE"}
out["H6_data"] = h6; out["H6"] = {m: x["verdict"] for m, x in h6.items()}; say("H6", h6)

# H7
E = np.eye(2); wz, wx, wi = (E + 1j * Z) / S2, (E + 1j * X) / S2, (E - 1j * X) / S2; ez, ex = np.array([0, 0, 1.]), np.array([1., 0, 0])
named = dict(R=R, CNOT=CNOT, dressed_CNOT=np.kron(wx @ wz, wx) @ CNOT @ np.kron(wi, E), ZX_generator=G(ez, ex), CZ=CZ, ZZ_generator=G(ez, ez), iSWAP=ISWAP, SWAP=SWAP, identity=np.eye(4, dtype=complex))
L = published(fresh(1024), n, n); e7 = {k: S(L, g, n, n) for k, g in named.items()}; gap = h12[10]["published"]["A_minus_C"][0]; h7 = {}
for k, e in e7.items(): d = e - e7["R"]; h = 2.576 * d.std(ddof=1) / math.sqrt(len(d)); h7[k] = {"ybe_residual": ybe_residual(named[k]), "S": float(e.mean()), "minus_R": [float(d.mean()), float(d.mean() - h), float(d.mean() + h)]}
ok = all(max(abs(h7[k]["minus_R"][1]), abs(h7[k]["minus_R"][2])) < .1 * gap for k in ("CNOT", "dressed_CNOT", "ZX_generator")) and all(h7[k]["minus_R"][2] < -.5 * gap for k in ("CZ", "ZZ_generator")) and all(h7[k]["S"] < 1e-9 for k in ("SWAP", "identity"))
out["H7_data"] = h7; out["H7"] = "AS PREDICTED" if ok else "NOT AS PREDICTED"; say("H7", h7)

# H8: braid solutions in the CNOT class, two-sided dressings of exp(i pi/4 Z.Z)
def su2(x): w, a_, b_, c_ = x / np.linalg.norm(x); return np.array([[w - 1j*c_, -b_ - 1j*a_], [b_ - 1j*a_, w + 1j*c_]])
base = G(ez, ez)
def parts(x): return [su2(x[4*k:4*k + 4]) for k in range(4)]
def f(x):
    u, v_, a_, b_ = parts(x); g = np.kron(u, v_) @ base @ np.kron(a_, b_); p1, p2 = np.kron(g, I2), np.kron(I2, g); d = (p1 @ p2 @ p1 - p2 @ p1 @ p2).ravel(); return np.r_[d.real, d.imag]
ks = []
for _ in range(300):
    s = least_squares(f, r.standard_normal(16), xtol=1e-15, ftol=1e-15, gtol=1e-15, max_nfev=300)
    if np.linalg.norm(s.fun) < 1e-8: u, v_, a_, b_ = parts(s.x); ks.append(float(((rot3(v_) @ ez @ (rot3(a_).T @ ez)) ** 2 + (rot3(u) @ ez @ (rot3(b_).T @ ez)) ** 2) / 2))
out["H8_data"] = {"starts": 300, "solutions": len(ks), "max_kappa": max(ks) if ks else None}; out["H8"] = "SUPPORTED" if ks and max(ks) < 1e-6 else "NOT SUPPORTED"; say("H8", out["H8_data"])

# A5, corrected rule. Fresh paired seeds, per-gate angle errors along each gate's own generator
n, d, B5 = 10, 16, 2048; L = published(fresh(B5), d, n); a5 = {}
YXm, ZXm = np.kron(Y, X), np.kron(Z, X)
def noisy(ax, g, dl): return lambda l, i: g @ (np.cos(dl[:, l, i])[:, None, None] * np.eye(4) + 1j * np.sin(dl[:, l, i])[:, None, None] * ax)
ideal = {k: evolve(L, g, n, d) for k, g in (("yb", R), ("cnot", CNOT))}
for sg in (.01, .03, .1):
    dl = r.normal(0, sg, (B5, d, 5)); inf = {k: 1 - np.abs(np.einsum("ij,ij->i", ideal[k].conj(), run(L, noisy(ax, g, dl), n, d))) ** 2 for k, g, ax in (("yb", R, YXm), ("cnot", CNOT, ZXm))}
    x = inf["yb"] - inf["cnot"]; h = 1.96 * x.std(ddof=1) / math.sqrt(B5); ci = [float(x.mean()), float(x.mean() - h), float(x.mean() + h)]; mg = .02 * float(inf["cnot"].mean())
    a5[sg] = {"yb": float(inf["yb"].mean()), "cnot": float(inf["cnot"].mean()), "yb_minus_cnot": ci, "margin": mg, "verdict": a5_rule(ci[1], ci[2], mg)}
out["A5"] = a5; say("A5", a5)
out["runtime_s"] = time.time() - T0; json.dump(out, open(sys.argv[1], "w"), indent=1)
print({k: v for k, v in out.items() if isinstance(v, str)}, out["H6"], {k: v["verdict"] for k, v in a5.items()})
