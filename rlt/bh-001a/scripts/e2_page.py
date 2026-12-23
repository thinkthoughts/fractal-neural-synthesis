"""Page-curve comparison of the YB circuit with controls. A1, A2, A5, A6 of PROTOCOL.md."""
import json, math, sys, time
import numpy as np
from bhlib import *
out = {}; t0 = time.time()
n, d = 10, 16
pg = np.array([page(k, n) for k in range(n + 1)])
def ci(x): x = np.asarray(x); m = x.mean(); h = 1.96 * x.std(ddof=1) / math.sqrt(len(x)); return [float(m), float(m - h), float(m + h)]
def haar_gates(seeds, tag=b"su4"):
    cache = [[[None] * 5 for _ in range(d)] for _ in seeds]
    G = np.empty((len(seeds), d, 5, 4, 4), complex)
    for b, s in enumerate(seeds):
        r = rng_of(s, tag)
        for l in range(d):
            for i in range(5): G[b, l, i] = haar_u(r, 4)
    return lambda l, i: G[:, l, i]
def prng(seeds, n):
    st = np.empty((len(seeds), 1 << n), complex)
    for b, s in enumerate(seeds):
        r = rng_of(s, b"state"); v = r.standard_normal(1 << n) + 1j * r.standard_normal(1 << n); st[b] = v / np.linalg.norm(v)
    return st
fixed = dict(yb=R, cnot=CNOT, dressed=DRESSED, iswap=ISWAP, cz=CZ, swap=SWAP, none=np.eye(4))

# --- 16 published seeds, independent code
sd = [seed(UPSTREAM, i) for i in range(16)]; L = locals_for(sd, d, n)
C16 = {k: curve(run(L, G, n, d), n) for k, G in fixed.items()}
C16["haar2"] = curve(run(L, haar_gates(sd), n, d), n); C16["prng"] = curve(prng(sd, n), n)
out["published_16_seeds"] = {k: dict(zip(("r2", "rmse_nats"), fit(c.mean(0), pg)), S5_mean=float(c[:, 5].mean()), S5_sd=float(c[:, 5].std())) for k, c in C16.items()}
rb = np.random.default_rng(1); idx = rb.integers(0, 16, (20000, 16))
diff = [fit(C16["yb"][i].mean(0), pg)[1] - fit(C16["cnot"][i].mean(0), pg)[1] for i in idx]
out["published_16_rmse_diff_yb_minus_cnot"] = {"value": fit(C16["yb"].mean(0), pg)[1] - fit(C16["cnot"].mean(0), pg)[1], "bootstrap95": [float(v) for v in np.percentile(diff, [2.5, 97.5])]}

# --- fresh seeds
B = 2048; sd = [seed(FRESH, i) for i in range(B)]; L = locals_for(sd, d, n)
half, full = {}, {}
for k, G in list(fixed.items()) + [("haar2", haar_gates(sd))]:
    if k in ("swap", "none"): LL, ss = L[:64], 64
    else: LL, ss = L, B
    h = []
    st = run(LL, G, n, d, hook=lambda l, s: h.append(entropy(s, 5, n)))
    half[k], full[k] = np.array(h), curve(st, n); print(k, round(time.time() - t0, 1), flush=True)
full["prng"] = curve(prng(sd, n), n)
out["fresh"] = {"n_seeds": B, "arms": {k: dict(zip(("r2", "rmse_nats"), fit(c.mean(0), pg)), S5_minus_page=[v for v in ci(c[:, 5] - pg[5])]) for k, c in full.items()}}
out["fresh"]["paired_S5_yb_minus"] = {k: ci(full["yb"][:, 5] - full[k][:, 5]) for k in ("cnot", "dressed", "cz", "iswap", "haar2", "prng")}
out["fresh"]["half_cut_mean_by_depth"] = {k: h.mean(1).tolist() for k, h in half.items()}
out["fresh"]["paired_by_depth_yb_minus_cnot"] = [ci(half["yb"][l] - half["cnot"][l]) for l in range(d)]
out["fresh"]["paired_by_depth_yb_minus_dressed"] = [ci(half["yb"][l] - half["dressed"][l]) for l in range(d)]
# spread of the 16-seed RMSE statistic itself: how often does a 16-seed draw rank yb above cnot?
g = np.random.default_rng(2); r16 = []
for _ in range(4000):
    i = g.integers(0, B, 16); r16.append([fit(full[k][i].mean(0), pg)[1] for k in ("yb", "cnot", "prng")])
r16 = np.array(r16)
out["fresh"]["rmse16_percentiles_5_50_95"] = {k: np.percentile(r16[:, j], [5, 50, 95]).tolist() for j, k in enumerate(("yb", "cnot", "prng"))}
out["fresh"]["fraction_of_16_seed_draws_with_yb_rmse_below_cnot"] = float((r16[:, 0] < r16[:, 1]).mean())

# --- exactly Haar locals: equality in law follows from local equivalence
def haar_locals(B, tag):
    r = np.random.default_rng(tag); return np.array([[[haar_u(r, 2) for _ in range(n)] for _ in range(6)] for _ in range(B)])
hl = {k: curve(run(haar_locals(1024, t), G, n, 6), n)[:, 5] for k, G, t in (("yb", R, 11), ("cnot", CNOT, 12))}
out["haar_locals_depth6_S5"] = {k: ci(v) for k, v in hl.items()}
dm = hl["yb"].mean() - hl["cnot"].mean(); se = math.sqrt(sum(v.var(ddof=1) / len(v) for v in hl.values()))
out["haar_locals_depth6_z"] = float(dm / se)
out["cayley_local_q0sq_mean_vs_haar"] = [float((np.trace(L, axis1=-2, axis2=-1).real ** 2 / 4).mean()), 0.25]
print("haar locals", round(time.time() - t0, 1), flush=True)

# --- YBE residual against Page agreement along R(theta)
rows = []
for f in (0, .25, .5, .75, .9, 1, 1.1, 1.25, 1.5, 1.75, 2):
    t = f * math.pi / 4; s = entropy(run(L[:256], rtheta(t), n, d), 5, n) - pg[5]
    rows.append({"theta_over_pi4": f, "ybe_residual": ybe_residual(rtheta(t)), "S5_minus_page": ci(s)})
out["theta_family"] = rows

# --- depth to 99% of the Page value
sc = {}
for m, bs, dd in ((4, 512, 24), (6, 512, 24), (8, 512, 24), (10, 256, 24), (12, 96, 24)):
    LL = locals_for([seed(FRESH + "-scale", i) for i in range(bs)], dd, m); sc[m] = {}
    for k in ("yb", "cnot", "dressed", "iswap"):
        h = []; run(LL, fixed[k], m, dd, hook=lambda l, s: h.append(entropy(s, m // 2, m).mean() / page(m // 2, m)))
        sc[m][k] = {"depth99": next((i + 1 for i, v in enumerate(h) if v >= .99), None), "ratio_by_depth": h}
    print("n", m, {k: v["depth99"] for k, v in sc[m].items()}, round(time.time() - t0, 1), flush=True)
out["scaling"] = sc

# --- coherent over-rotation: same angle errors on both gates
def noisy(axis, G, dl): return lambda l, i: G @ (np.cos(dl[:, l, i])[:, None, None] * np.eye(4) + 1j * np.sin(dl[:, l, i])[:, None, None] * axis)
out["over_rotation"] = []
for sg in (.01, .03, .1):
    dl = np.random.default_rng(5).normal(0, sg, (512, d, 5)); inf = {}
    for k, G, ax in (("yb", R, YX), ("cnot", CNOT, np.kron(Z, X))):
        a, b = run(L[:512], G, n, d), run(L[:512], noisy(ax, G, dl), n, d); inf[k] = 1 - np.abs(np.einsum("ij,ij->i", a.conj(), b)) ** 2
    out["over_rotation"].append({"sigma": sg, "yb": ci(inf["yb"]), "cnot": ci(inf["cnot"]), "paired_yb_minus_cnot": ci(inf["yb"] - inf["cnot"])})
out["runtime_s"] = time.time() - t0
json.dump(out, open(sys.argv[1], "w"), indent=1)
o = dict(out); o["fresh"] = {k: v for k, v in out["fresh"].items() if "depth" not in k}; o.pop("scaling")
print(json.dumps(o, indent=None))
for l in (0, 1, 2, 3, 4, 5, 6, 7, 9, 11, 15): print(l + 1, *[f"{k}={half[k][l].mean():.4f}" for k in ("yb", "cnot", "dressed", "iswap", "haar2")], [round(v, 4) for v in out["fresh"]["paired_by_depth_yb_minus_cnot"][l]], [round(v, 4) for v in out["fresh"]["paired_by_depth_yb_minus_dressed"][l]])
