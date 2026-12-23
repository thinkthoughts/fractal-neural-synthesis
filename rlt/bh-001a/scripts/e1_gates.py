"""YBE, unitarity and gate-class checks: exact where integers allow it, with controls."""
import itertools, json, math, sys
import numpy as np
from bhlib import *

out = {}
# exact integer YBE residual, R scaled by sqrt(2)
def ires(M):
    I = np.eye(2, dtype=int); a, b = np.kron(M, I), np.kron(I, M)
    return int(np.abs(a @ b @ a - b @ a @ b).sum())
out["ybe_exact_integer_abs_sum"] = {"R_int": ires(R_INT), "CNOT": ires(CNOT_INT), "SWAP": ires(SWAP.real.astype(int)),
    "CZ": ires(CZ.real.astype(int)), "R_int_one_sign_flipped": ires(np.where(np.arange(16).reshape(4, 4) == 9, 1, R_INT))}
out["RtR_exact_equals_2I"] = bool((R_INT.T @ R_INT == 2 * np.eye(4, dtype=int)).all())
out["ybe_float_frobenius"] = {k: ybe_residual(v) for k, v in dict(R=R, CNOT=CNOT, CZ=CZ, SWAP=SWAP, ISWAP=ISWAP, dressed=DRESSED).items()}
# residual along R(theta): closed form 4|sin t cos 2t|
th = np.linspace(0, math.pi / 2, 41)
out["ybe_theta_family_max_dev_from_closed_form"] = max(abs(ybe_residual(rtheta(t)) - 4 * abs(math.sin(t) * math.cos(2 * t))) for t in th)
out["R_equals_exp_i_pi4_YX_err"] = float(np.linalg.norm(rtheta(math.pi / 4) - R))
# Clifford test: conjugation maps every generator to a signed Pauli string
P = {"I": np.eye(2), "X": X, "Y": Y, "Z": Z}
S = {a + b: np.kron(P[a], P[b]) for a, b in itertools.product("IXYZ", repeat=2)}
def cliff(G):
    m = {}
    for g in ("XI", "ZI", "IX", "IZ"):
        C = G @ S[g] @ G.conj().T
        hit = [(("+" if s > 0 else "-") + k) for k, v in S.items() for s in (1, -1) if np.linalg.norm(C - s * v) < 1e-12]
        m[g] = hit[0] if hit else None
    return m
Tg = np.kron(np.diag([1, np.exp(1j * math.pi / 4)]), I2)
out["clifford_action"] = {"R": cliff(R), "CNOT": cliff(CNOT), "control_T_gate_dressed_R": cliff(Tg @ R)}
# local invariants (Makhlin) G1, G2
Q = np.array([[1, 0, 0, 1j], [0, 1j, 1, 0], [0, 1j, -1, 0], [1, 0, 0, -1j]]) / S2
def makhlin(G):
    m = Q.conj().T @ G @ Q; m = m.T @ m; d = np.linalg.det(G); t = np.trace(m)
    a, b = t * t / (16 * d), (t * t - np.trace(m @ m)) / (4 * d)
    return [round(a.real, 10) + 0.0, round(a.imag, 10) + 0.0, round(b.real, 10) + 0.0]
out["makhlin_invariants_G1re_G1im_G2"] = {k: makhlin(v) for k, v in dict(R=R, CNOT=CNOT, CZ=CZ, dressed=DRESSED, ISWAP=ISWAP, SWAP=SWAP).items()}
# exact Gaussian-integer identity ((I+iX)(I+iZ) x (I+iX)) CNOT ((I-iX) x I) = (2+2i) R_int
E = np.eye(2)
lhs = np.kron((E + 1j * X) @ (E + 1j * Z), E + 1j * X) @ CNOT @ np.kron(E - 1j * X, E)
out["local_equivalence_identity_max_abs_err"] = float(np.abs(lhs - (2 + 2j) * R_INT).max())
# rewrite: every YB circuit is a CNOT circuit with constant extra locals (same seed)
n, d = 10, 16
L = locals_for([seed(UPSTREAM, i) for i in range(16)], d, n)
a = run(L, R, n, d)
W1, W2, W3 = (E + 1j * X) @ (E + 1j * Z) / 2, (E + 1j * X) / S2, (E - 1j * X) / S2
L2 = L.copy(); post = [np.eye(2, dtype=complex)] * n
for l in range(d):
    for q in range(n): L2[:, l, q] = L[:, l, q] @ post[q]
    for (p, q) in pairs(l, n):
        L2[:, l, p] = W3 @ L2[:, l, p]; post[p], post[q] = W1, W2
b = run(L2, CNOT, n, d)
for q in range(n): b = ap1(b, post[q], q, n)
ov = np.einsum("ij,ij->i", a.conj(), b)
out["yb_as_cnot_circuit"] = {"min_overlap": float(np.abs(ov).min()), "max_state_diff_up_to_phase": float(np.abs(b * (ov.conj() / abs(ov))[:, None] - a).max()),
    "max_entropy_diff_nats": float(np.abs(curve(a, n) - curve(b, n)).max())}
c = run(L, CNOT, n, d)
out["control_plain_cnot_overlap_max"] = float(np.abs(np.einsum("ij,ij->i", a.conj(), c)).max())
# YBE rewrite sites: walk the gate list and look for two R gates sharing a qubit with no local between
def braid_sites(with_locals):
    clean, sites, cnt = [None] * n, 0, 0   # clean[q] = pair of the last R on q if nothing followed it
    for l in range(d):
        if with_locals: clean = [None] * n
        for p in pairs(l, n):
            sites += any(clean[q] not in (None, p) for q in p); cnt += 1
            for q in p: clean[q] = p
    return cnt, sites
out["two_qubit_gates"], out["adjacent_R_sites_upstream_circuit"] = braid_sites(True)
out["adjacent_R_sites_control_without_locals"] = braid_sites(False)[1]
# R brickwork without locals: largest one-qubit entropy after 10 and 20 layers (0 for all qubits means a product state)
pr = {}
def q1(l, s):
    if l + 1 in (5, 10, 20): pr[l + 1] = max(float(entropy(np.moveaxis(s.reshape([1] + [2] * n), q + 1, 1).reshape(1, -1), 1, n)[0]) for q in range(n))
run(np.broadcast_to(np.eye(2, dtype=complex), (1, 20, n, 2, 2)), R, n, 20, hook=q1)
out["pure_R_brickwork_max_one_qubit_entropy"] = pr
json.dump(out, open(sys.argv[1], "w"), indent=1); print(json.dumps(out, indent=1))
