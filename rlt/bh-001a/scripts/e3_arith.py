"""Unitarity at gate and composed level, exact arithmetic, bit growth, storage and runtime. A3, A4."""
import json, math, sys, time
from fractions import Fraction
import numpy as np
from bhlib import *
out = {}; n, d = 10, 16

# --- 1000-step Cayley product. U = w - i v.sigma, so products are quaternion products.
T, eps = 1000, Fraction(1, 20)
gens = np.random.default_rng(20261219).integers(-16, 17, (T, 3))
CP = (1, 10, 50, 100, 250, 500, 1000)
def qmul(p, q):
    a, b, c, e = p; w, x, y, z = q
    return (a*w - b*x - c*y - e*z, a*x + w*b + c*z - e*y, a*y + w*c + e*x - b*z, a*z + w*e + b*y - c*x)
acc, D, ex, t0 = (1, 0, 0, 0), 1, {}, time.perf_counter()
for t in range(1, T + 1):
    a, b, c = (int(v) for v in gens[t - 1]); r = a*a + b*b + c*c   # generator (a,b,c)/320, denominators cleared
    acc = qmul((102400 - r, 640*a, 640*b, 640*c), acc); D *= 102400 + r
    if t in CP:
        g = math.gcd(D, *acc)
        ex[t] = {"exact_unitary": sum(v*v for v in acc) == D*D, "unreduced_denominator_bits": D.bit_length(), "reduced_denominator_bits": (D // g).bit_length(),
                 "elapsed_s": time.perf_counter() - t0, "q": [float(Fraction(v, D)) for v in acc]}
def u2(q): w, x, y, z = q; return np.array([[w - 1j*z, -y - 1j*x], [y - 1j*x, w + 1j*z]])
def flt(dt, renorm):
    """Complex 2x2 product with separate real/imaginary parts in dtype dt (upstream's symplectic form, compact)."""
    def step(a, b, c):
        a, b, c = (dt(int(v)) * dt(0.05) / dt(16) for v in (a, b, c)); r = [a*a, b*b, c*c]
        De = dt(1) + r[0] + r[1] + r[2]; s = dt(1) - r[0] - r[1] - r[2]; two = dt(2)
        return np.array([[s, -two*b], [two*b, s]], dt) / De, np.array([[-two*c, -two*a], [-two*a, two*c]], dt) / De
    A, Bm, res = np.eye(2, dtype=dt), np.zeros((2, 2), dt), {}
    for t in range(1, T + 1):
        p, q = step(*gens[t - 1]); A, Bm = (p @ A - q @ Bm).astype(dt), (p @ Bm + q @ A).astype(dt)
        if renorm:
            s = dt(1) / np.sqrt((A[:, 0]**2 + Bm[:, 0]**2).sum(dtype=dt)); A, Bm = (A * s).astype(dt), (Bm * s).astype(dt)
        if t in CP:
            U = A.astype(float) + 1j * Bm.astype(float)
            res[t] = {"unitarity_fro": float(np.linalg.norm(U.conj().T @ U - np.eye(2))), "distance_to_exact_fro": float(np.linalg.norm(U - u2(ex[t]["q"])))}
    return res
out["cayley_1000"] = {"exact": ex, **{f"{k}{'_renormalised' if r else ''}": flt(dt, r) for k, dt in (("fp16", np.float16), ("fp32", np.float32), ("fp64", np.float64)) for r in (False, True)}}
bad = (102400 - 9, 640*3, 0, 1); out["cayley_1000"]["control_corrupted_step_is_unitary"] = sum(v*v for v in bad) == (102400 + 9)**2

# --- composed circuit, floating point, full unitary matrix (every basis state)
def ap(st, G, qs, n, dt):
    """st = (re, im) arrays of shape (2**n, cols); G complex 2^k matrix rounded to dt."""
    gr, gi = np.asarray(G).real.astype(dt), np.asarray(G).imag.astype(dt); k = len(qs); outp = []
    ts = [np.moveaxis(s.reshape([2]*n + [-1]), qs, range(k)) for s in st]; sh = ts[0].shape
    x, y = (t.reshape(1 << k, -1) for t in ts)
    def mm(g, v):  # accumulate in dt, skipping structural zeros
        r = np.zeros_like(v)
        for i in range(1 << k):
            for j in range(1 << k):
                if g[i, j]: r[i] = r[i] + (v[j] if g[i, j] == 1 else -v[j] if g[i, j] == -1 else g[i, j] * v[j])
        return r
    re, im = mm(gr, x) - mm(gi, y), mm(gr, y) + mm(gi, x)
    return [np.ascontiguousarray(np.moveaxis(t.reshape(sh), range(k), qs)).reshape(1 << n, -1) for t in (re, im)]
def compose(gate, L, n, dt, first=None):
    st = [np.eye(1 << n, dtype=dt), np.zeros((1 << n, 1 << n), dt)]
    if first is not None: st = ap(st, first, [0], n, dt)
    for l in range(d):
        for q in range(n): st = ap(st, L[l, q], [q], n, dt)
        for a, b in pairs(l, n): st = ap(st, gate, [a, b], n, dt)
    return st[0].astype(float) + 1j * st[1].astype(float)
def uerr(U): return float(np.linalg.norm(U.conj().T @ U - np.eye(len(U))) / math.sqrt(len(U)))
m, res = 6, {}
Ls = locals_for([seed(UPSTREAM, i) for i in range(16)], d, m)
for nm, dt in (("fp16", np.float16), ("fp32", np.float32), ("fp64", np.float64)):
    res[nm] = {g: [uerr(compose(G, Ls[i], m, dt)) for i in range(16)] for g, G in (("yb", R), ("cnot", CNOT), ("dressed", DRESSED))}
    res[nm] = {g: {"mean": float(np.mean(v)), "min": min(v), "max": max(v)} for g, v in res[nm].items()} | {"pairs_with_yb_below_cnot": int(sum(a < b for a, b in zip(res[nm]["yb"], res[nm]["cnot"])))}
out["composed_unitary_n6_normalised_fro"] = res
L10 = locals_for([seed(UPSTREAM, 0)], d, n)[0]
out["composed_unitary_n10_fp64_seed0"] = {g: uerr(compose(G, L10, n, np.float64)) for g, G in (("yb", R), ("cnot", CNOT))}
# control: a non-unitary first gate that fixes |0>. The state-norm test cannot see it.
U = compose(R, Ls[0], m, np.float64, first=np.diag([1, .5]))
out["control_nonunitary_gate"] = {"state_norm_error_from_zero_state": abs(float(np.vdot(U[:, 0], U[:, 0]).real) - 1), "full_unitarity_error": uerr(U)}
out["control_gate_scaled_1e-3_state_norm_error"] = abs(float(np.linalg.norm(run(L10[None], R * 1.001, n, d))**2) - 1)

# --- exact composed circuit on n=10 in Z[i] with denominators cleared
def exact(kind, sd):
    N = 1 << n; re, im = np.array([0]*N, object), np.array([0]*N, object); re[0] = 1; Dn, hs, bits = 1, 0, []; t0 = time.perf_counter()
    for l in range(d):
        for q in range(n):
            a, b, c = seed_ints(sd, l, q); Q = 8192; r = a*a + b*b + c*c; s = Q*Q - r; Dn *= Q*Q + r
            u, v = re.reshape(1 << q, 2, -1), im.reshape(1 << q, 2, -1); x0, x1, y0, y1 = u[:, 0], u[:, 1], v[:, 0], v[:, 1]; k = 2*Q; a, b, c = k*a, k*b, k*c
            nr, ni = np.empty_like(u), np.empty_like(v)
            nr[:, 0], ni[:, 0] = s*x0 + c*y0 - b*x1 + a*y1, s*y0 - c*x0 - b*y1 - a*x1
            nr[:, 1], ni[:, 1] = b*x0 + a*y0 + s*x1 - c*y1, b*y0 - a*x0 + s*y1 + c*x1
            re, im = nr.reshape(-1), ni.reshape(-1)
        for p, q in pairs(l, n):
            rs = []
            for v in (re, im):
                t = np.moveaxis(v.reshape([2]*n), [p, q], [0, 1]); w = np.empty_like(t)
                if kind == "yb": w[0, 0], w[0, 1], w[1, 0], w[1, 1] = t[0, 0]+t[1, 1], t[0, 1]+t[1, 0], t[1, 0]-t[0, 1], t[1, 1]-t[0, 0]
                else: w[0, 0], w[0, 1], w[1, 0], w[1, 1] = t[0, 0], t[0, 1], t[1, 1], t[1, 0]
                rs.append(np.moveaxis(w, [0, 1], [p, q]).reshape(-1))
            re, im = rs; hs += kind == "yb"
        bits.append(max(abs(v).bit_length() for v in np.concatenate([re, im])))
    dt = time.perf_counter() - t0
    ok = sum(v*v for v in re) + sum(v*v for v in im) == Dn*Dn * 2**hs
    st = np.array([complex(Fraction(x, Dn), Fraction(y, Dn)) for x, y in zip(re, im)]) / 2**(hs/2)
    total = sum(abs(v).bit_length() for v in np.concatenate([re, im])) // 8
    return st, {"exact_norm_identity": ok, "seconds": dt, "max_numerator_bits_by_layer": bits, "denominator_bits": Dn.bit_length(), "sqrt2_factors": hs, "state_bytes": total, "fp64_state_bytes": 16 * N}
out["exact_circuit_n10"] = {}
for k, G in (("yb", R), ("cnot", CNOT)):
    st, info = exact(k, seed(UPSTREAM, 0)); f = run(L10[None], G, n, d)[0]; info["fp64_max_amplitude_error"] = float(np.abs(f - st).max()); info["fp64_S5_error_nats"] = float(abs(entropy(f[None], 5, n) - entropy(st[None], 5, n))[0]); out["exact_circuit_n10"][k] = info

# --- runtime
def timeit(f, r=7):
    v = []
    for _ in range(r): t = time.perf_counter(); f(); v.append(time.perf_counter() - t)
    return min(v)
rnd = np.random.default_rng(0); s = rnd.standard_normal((1, 1 << 20)) + 0j
def cnot_perm(st): t = st.reshape(1 << 9, 4, -1); t[:, [2, 3]] = t[:, [3, 2]]
out["gate_time_n20_s"] = {"R_dense_4x4": timeit(lambda: ap2(s, R, 9, 10, 20)), "CNOT_dense_4x4": timeit(lambda: ap2(s, CNOT, 9, 10, 20)), "CNOT_permutation": timeit(lambda: cnot_perm(s))}
out["circuit_time_n10_s"] = {"yb": timeit(lambda: run(L10[None], R, n, d)), "cnot": timeit(lambda: run(L10[None], CNOT, n, d)), "seed_expansion_160_sha256": timeit(lambda: locals_for([seed(UPSTREAM, 0)], d, n))}

# --- storage accounting, n = 10, depth 16
out["storage_bytes_n10"] = {"seed": 32, "expanded_int16_generators": 160 * 6, "expanded_complex128_locals": 160 * 64, "state_vector_working_memory": 16 << n, "dense_unitary": 16 << (2 * n),
    "ratio_dense_over_seed": (16 << 2 * n) / 32, "ratio_expanded_parameters_over_seed": 960 / 32, "prng_state_baseline_seed": 32}
out["working_memory_bytes_by_n"] = {k: 16 << k for k in (10, 15, 20, 25, 30, 32)}
json.dump(out, open(sys.argv[1], "w"), indent=1); print(json.dumps(out))
