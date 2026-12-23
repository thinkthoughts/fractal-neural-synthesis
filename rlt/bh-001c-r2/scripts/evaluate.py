"""Lean circuit against the published simulation. evaluate.py LEAN OLEAN_DIR WORKDIR [m depth]
The generators come from the published seed rule; the reference state comes from the sealed 001A code."""
import decimal, os, pathlib, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent.parent / "bh-001a/scripts"))
from bhlib import *
lean, odir, work = sys.argv[1:4]; m, L = (int(x) for x in sys.argv[4:6]) if len(sys.argv) > 4 else (5, 16); n = 2 * m
s = seed(UPSTREAM, 0); g = [seed_ints(s, l, q) for l in range(L) for q in range(n)]
sys.set_int_max_str_digits(0); decimal.getcontext().prec = 60
def go(gens, name):
    f = pathlib.Path(work) / name; f.write_text((H.parent / "lean/Evaluate.lean").read_text().replace("MM", str(m)).replace("LL", str(L)).replace("GENS", ", ".join(map(str, gens))))
    p = subprocess.run([lean, "--run", str(f)], env={**os.environ, "LEAN_PATH": odir}, capture_output=True, text=True)
    if p.returncode: sys.exit(p.stdout[-2000:] + p.stderr[-2000:])
    o = p.stdout.splitlines(); S, N, G = (int(o[i].split()[1]) for i in range(3)); r = decimal.Decimal(S).sqrt()
    return S, N, G, np.array([complex(*(float(decimal.Decimal(int(v)) / r) for v in l.split())) for l in o[3:]])
ref = run(locals_for([s], L, n), R, n, L)[0]; S, N, G, v = go(g, "Eval.lean"); e = float(np.abs(v - ref).max())
from math import prod
want = prod((8192**2 + a*a + b*b + c*c) ** 2 for a, b, c in g) * 2 ** (L * m)
# control: two rotations exchanged between layers must give a different state
h = list(g); h[0], h[n] = h[n], h[0]; bad = float(np.abs(go(h, "EvalBad.lean")[3] - ref).max())
ok = len(v) == 1 << n and e < 1e-13 and S == N == want and G == L * (n + m) and bad > 1e-3
print(f"n={n} depth={L}: {G} gates, {len(v)} amplitudes, max difference {e:.2e}, exact norm = scale = formula: {S == N == want} ({S.bit_length()} bits), reordered control differs by {bad:.2e}")
sys.exit(0 if ok else 1)
