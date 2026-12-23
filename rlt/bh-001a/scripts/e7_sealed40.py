"""Recompute the 'sealed 40-core' curve from its published formulas, then ablate the model terms."""
import json, math, sys
import numpy as np
N, C, S0 = 40000, 40, 1e4; cx, cy = -49058 / 65536, 6422 / 65536
t = np.concatenate([np.linspace(c * 1000 / N, (c + 1) * 1000 / N, 1000) for c in range(C)]); i = np.arange(N)
bh = S0 * np.maximum(0, 1 - t) ** (2 / 3); hw = S0 * t; ideal = np.minimum(hw, bh); ph = i * .0137 + cx * np.cos(t * math.pi) + cy * np.sin(t * math.pi)
code = np.array([abs(int(a) * 17 + int(p * 1000)) % 9 for a, p in zip(i, ph)])
def r2(y): return float(1 - ((y - ideal) ** 2).sum() / ((ideal - ideal.mean()) ** 2).sum())
def model(sinus=.015, z9=.02, page=.5): return np.where(t <= page, hw * (1 - sinus * np.sin(ph)), bh + code / 9 * z9 * bh)
tc = float(t[np.argmin(np.abs(hw - bh))]); y = model()
json.dump(o := {"r2_full_model": r2(y), "rmse": float(np.sqrt(((y - ideal) ** 2).mean())), "r2_without_Z9_term": r2(model(z9=0)), "r2_without_Z9_and_phase_terms": r2(model(0, 0)),
  "r2_without_both_and_switch_at_true_crossing": r2(model(0, 0, tc)), "true_crossing_t": tc, "code_switch_t": .5}, open(sys.argv[1], "w"), indent=1); print(json.dumps(o))
