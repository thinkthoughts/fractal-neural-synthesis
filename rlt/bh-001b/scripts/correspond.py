"""Lean definition vs simulated circuit: evaluates `published 4 2` on published seed 0. Usage: correspond.py LEAN OLEAN_DIR WORKFILE"""
import decimal, os, pathlib, re, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent.parent / "bh-001a/scripts"))
from bhlib import *
lean, odir, work = sys.argv[1:]; s = seed(UPSTREAM, 0); g = [seed_ints(s, l, q) for l in range(2) for q in range(4)]
open(work, "w").write((H.parent / "lean/Correspond.lean").read_text().replace("GENS", str(g)))
p = subprocess.run([lean, work], env={**os.environ, "LEAN_PATH": odir}, capture_output=True, text=True); q = p.stdout.splitlines()
if p.returncode or len(q) < 2: sys.exit(p.stdout + p.stderr)
amp = re.findall(r"(-?\d+) (-?\d+)", q[0]); sc = int(q[1]); decimal.getcontext().prec = 60; r = decimal.Decimal(sc).sqrt()
v = np.array([complex(float(decimal.Decimal(a) / r), float(decimal.Decimal(b) / r)) for a, b in amp]); e = float(np.abs(v - run(locals_for([s], 2, 4), R, 4, 2)[0]).max()); ex = sum(int(a) ** 2 + int(b) ** 2 for a, b in amp) == sc
print(f"{len(amp)} amplitudes, max difference {e:.2e}, exact norm identity {ex}"); sys.exit(0 if len(amp) == 16 and e < 1e-14 and ex else 1)
