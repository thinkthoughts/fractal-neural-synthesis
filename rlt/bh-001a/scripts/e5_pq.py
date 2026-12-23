"""Amendment 2: vary only the YBE residual inside the CNOT class."""
import json, math, sys, time
import numpy as np
from scipy.stats import spearmanr
from bhlib import *

n, B = 10, 256; t0 = time.time(); sd = [seed(FRESH, i) for i in range(B)]; r = np.random.default_rng(77)
L, H = locals_for(sd, 16, n), haar_from_seed(sd, 16, n); sig = np.array([X, Y, Z]); pg = page(5, n)
unit = lambda: (lambda v: v / np.linalg.norm(v))(r.standard_normal(3))
def G(p, q): return math.sqrt(.5) * (np.eye(4) + 1j * np.kron(np.tensordot(p, sig, 1), np.tensordot(q, sig, 1)))
rows = []
for i in range(150):
    p, q = unit(), unit()
    if i < 50: q = np.cross(p, q); q /= np.linalg.norm(q)          # YBE holds exactly
    elif i < 75: q = p                                             # largest residual
    g = G(p, q); row = {"abs_pq": abs(float(p @ q)), "ybe": ybe_residual(g)}
    for nm, LL in (("cayley", L), ("haar", H)):
        h = {}; run(LL, g, n, 16, hook=lambda l, s: h.__setitem__(l + 1, float(entropy(s, 5, n).mean())) if l + 1 in (4, 8, 16) else None)
        row[nm] = h
    rows.append(row)
out = {"residual_over_abs_pq": sorted({round(x["ybe"] / x["abs_pq"], 9) for x in rows if x["abs_pq"] > 1e-6}), "gates": len(rows), "seeds": B, "summary": {}}
grp = lambda x: "ybe_exact" if x["ybe"] < 1e-9 else ("p_equals_q" if x["abs_pq"] > 1 - 1e-9 else "random")
for nm in ("cayley", "haar"):
    for d in (4, 8, 16):
        y = np.array([x[nm][d] for x in rows]); a = np.array([x["abs_pq"] for x in rows]); rho = spearmanr(a, y).statistic
        bs = [spearmanr(a[k], y[k]).statistic for k in (r.integers(0, len(a), len(a)) for _ in range(2000))]
        gm = {g: [float(np.mean(v)), float(np.min(v)), float(np.max(v))] for g in ("ybe_exact", "random", "p_equals_q") for v in [[x[nm][d] for x in rows if grp(x) == g]]}
        out["summary"][f"{nm}_depth{d}"] = {"spearman": float(rho), "bootstrap95": [float(v) for v in np.percentile(bs, [2.5, 97.5])], "S5_mean_min_max": gm}
ref = {}
for nm, LL in (("cayley", L), ("haar", H)):
    for k, g in (("R", R), ("CNOT", CNOT), ("iSWAP", ISWAP)):
        h = {}; run(LL, g, n, 16, hook=lambda l, s: h.__setitem__(l + 1, float(entropy(s, 5, n).mean())) if l + 1 in (4, 8, 16) else None); ref[f"{nm}_{k}"] = h
out["reference"] = ref; out["page_S5"] = pg; out["rows"] = rows; out["runtime_s"] = time.time() - t0
json.dump(out, open(sys.argv[1], "w"), indent=1); out.pop("rows"); print(json.dumps(out, indent=1))
