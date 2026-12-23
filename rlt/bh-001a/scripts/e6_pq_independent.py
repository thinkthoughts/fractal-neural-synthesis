"""Amendment 3: as e5_pq.py, with disjoint seeds for every gate."""
import json, math, sys, time
import numpy as np
from scipy.stats import spearmanr
from bhlib import *
n, B, t0 = 10, 192, time.time(); r = np.random.default_rng(78); sig = np.array([X, Y, Z])
unit = lambda: (lambda v: v / np.linalg.norm(v))(r.standard_normal(3))
def G(p, q): return math.sqrt(.5) * (np.eye(4) + 1j * np.kron(np.tensordot(p, sig, 1), np.tensordot(q, sig, 1)))
rows = []
for i in range(150):
    p, q = unit(), unit()
    if i < 50: q = np.cross(p, q); q /= np.linalg.norm(q)
    elif i < 75: q = p
    g = G(p, q); sd = [seed(f"{FRESH}-D1-{i}", j) for j in range(B)]; row = {"group": ("ybe_exact", "p_equals_q", "random")[(i >= 50) + (i >= 75)], "abs_pq": abs(float(p @ q)), "ybe": ybe_residual(g)}
    for nm, LL in (("cayley", locals_for(sd, 16, n)), ("haar", haar_from_seed(sd, 16, n))):
        h = {}; run(LL, g, n, 16, hook=lambda l, s: h.__setitem__(str(l + 1), float(entropy(s, 5, n).mean())) if l + 1 in (4, 8, 16) else None); row[nm] = h
    rows.append(row)
out = {"gates": 150, "seeds_per_gate": B, "summary": {}}
for nm in ("cayley", "haar"):
    for d in ("4", "8", "16"):
        y = np.array([x[nm][d] for x in rows]); a = np.array([x["abs_pq"] for x in rows])
        bs = [spearmanr(a[k], y[k]).statistic for k in (r.integers(0, 150, 150) for _ in range(2000))]
        g = {k: np.array([x[nm][d] for x in rows if x["group"] == k]) for k in ("ybe_exact", "random", "p_equals_q")}
        df = g["ybe_exact"].mean() - g["p_equals_q"].mean(); se = math.sqrt(sum(g[k].var(ddof=1) / len(g[k]) for k in ("ybe_exact", "p_equals_q")))
        out["summary"][f"{nm}_depth{d}"] = {"spearman": float(spearmanr(a, y).statistic), "ci95": [float(v) for v in np.percentile(bs, [2.5, 97.5])], "ybe_exact_minus_p_equals_q_nats": [float(df), float(df - 1.96 * se), float(df + 1.96 * se)], "group_means": {k: float(v.mean()) for k, v in g.items()}}
out["rows"] = rows; out["runtime_s"] = time.time() - t0
json.dump(out, open(sys.argv[1], "w"), indent=1); out.pop("rows"); print(json.dumps(out))
