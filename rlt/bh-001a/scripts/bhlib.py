"""Independent state-vector library for RLT-BH-001A.

Written from the definitions in Paper 7 v6.0 sec. 5. It imports nothing from upstream.
States are batched: shape (B, 2**n), qubit 0 is the most significant bit.
"""
import hashlib, math, struct
import numpy as np

S2 = math.sqrt(2.0)
I2 = np.eye(2)
X = np.array([[0, 1], [1, 0]], complex)
Y = np.array([[0, -1j], [1j, 0]], complex)
Z = np.diag([1, -1]).astype(complex)
R_INT = np.array([[1, 0, 0, 1], [0, 1, 1, 0], [0, -1, 1, 0], [-1, 0, 0, 1]])
CNOT_INT = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
R = R_INT.astype(complex) / S2
CNOT = CNOT_INT.astype(complex)
CZ = np.diag([1, 1, 1, -1]).astype(complex)
SWAP = np.eye(4)[[0, 2, 1, 3]].astype(complex)
ISWAP = np.array([[1, 0, 0, 0], [0, 0, 1j, 0], [0, 1j, 0, 0], [0, 0, 0, 1]])
YX = np.kron(Y, X)


def rtheta(t):
    """exp(i t Y⊗X); t = pi/4 is the upstream R."""
    return math.cos(t) * np.eye(4) + 1j * math.sin(t) * YX


def cayley(a, b, c):
    """(I - A)(I + A)^-1 with A as in Eq. (cayley_su2); arrays allowed."""
    a, b, c = (np.asarray(v, float) for v in (a, b, c))
    r = a * a + b * b + c * c
    D, s = 1 + r, 1 - r
    U = np.empty(a.shape + (2, 2), complex)
    U[..., 0, 0] = (s - 2j * c) / D
    U[..., 0, 1] = (-2 * b - 2j * a) / D
    U[..., 1, 0] = (2 * b - 2j * a) / D
    U[..., 1, 1] = (s + 2j * c) / D
    return U


U_FIX, V_FIX = cayley(1 / 3, -1 / 2, 2 / 5), cayley(-1 / 4, 2 / 3, 1 / 7)
DRESSED = np.kron(U_FIX, V_FIX) @ R


def seed(label, i):
    return hashlib.sha256(f"{label}-{i}".encode()).digest()


UPSTREAM = "WERR-PAPER7-V6-SEED"
FRESH = "RLT-BH-001A"


def seed_ints(sd, layer, site):
    return struct.unpack("<hhh", hashlib.sha256(sd + struct.pack("<HH", layer, site)).digest()[:6])


def locals_for(seeds, depth, n):
    """(B, depth, n, 2, 2) Cayley rotations derived from the 32-byte seeds."""
    t = np.array([[[seed_ints(s, l, q) for q in range(n)] for l in range(depth)] for s in seeds]) / 8192.0
    return cayley(t[..., 0], t[..., 1], t[..., 2])


def rng_of(sd, tag):
    return np.random.default_rng(np.frombuffer(hashlib.sha256(sd + tag).digest(), np.uint32))


def haar_u(rng, d):
    A = rng.standard_normal((d, d)) + 1j * rng.standard_normal((d, d))
    Q, T = np.linalg.qr(A)
    return Q * (np.diag(T) / np.abs(np.diag(T)))


def ap1(st, U, q, n):
    """U: (2,2) or (B,2,2)."""
    B = st.shape[0]
    t = st.reshape(B, 1 << q, 2, -1)
    U = np.broadcast_to(U, (B, 2, 2))[:, None]
    return np.matmul(U, t).reshape(B, -1)


def ap2(st, G, q1, q2, n):
    """G: (4,4) or (B,4,4); first tensor factor acts on q1."""
    B = st.shape[0]
    t = np.moveaxis(st.reshape([B] + [2] * n), [q1 + 1, q2 + 1], [1, 2])
    sh = t.shape
    G = np.broadcast_to(G, (B, 4, 4))
    t = np.matmul(G, t.reshape(B, 4, -1)).reshape(sh)
    return np.moveaxis(t, [1, 2], [q1 + 1, q2 + 1]).reshape(B, -1)


def pairs(layer, n):
    p = [(q, q + 1) for q in range(layer % 2, n - 1, 2)]
    return p + ([(n - 1, 0)] if layer % 2 else [])


def run(L, gate, n, depth, st=None, hook=None):
    """gate: matrix, or callable(layer, idx) giving (4,4) / (B,4,4)."""
    B = L.shape[0]
    if st is None:
        st = np.zeros((B, 1 << n), complex)
        st[:, 0] = 1
    for l in range(depth):
        for q in range(n):
            st = ap1(st, L[:, l, q], q, n)
        for i, (a, b) in enumerate(pairs(l, n)):
            st = ap2(st, gate(l, i) if callable(gate) else gate, a, b, n)
        if hook:
            hook(l, st)
    return st


def entropy(st, k, n):
    """Von Neumann entropy (nats) of the first k qubits, per batch element."""
    if k in (0, n):
        return np.zeros(len(st))
    p = np.linalg.svd(st.reshape(len(st), 1 << k, -1), compute_uv=False) ** 2
    return -np.sum(np.where(p > 1e-15, p * np.log(np.maximum(p, 1e-300)), 0), axis=1)


def page(k, n):
    m, N = 1 << min(k, n - k), 1 << max(k, n - k)
    return math.fsum(1 / j for j in range(N + 1, m * N + 1)) - (m - 1) / (2 * N)


def curve(st, n):
    return np.array([entropy(st, k, n) for k in range(n + 1)]).T


def fit(mean, pg):
    e = mean - pg
    return 1 - np.sum(e**2) / np.sum((pg - pg.mean()) ** 2), math.sqrt(np.mean(e**2))


def ybe_residual(G):
    a, b = np.kron(G, I2), np.kron(I2, G)
    return float(np.linalg.norm(a @ b @ a - b @ a @ b))


def haar_from_seed(sd, depth, n):
    """Exactly Haar SU(2) from the same 32-byte seeds: normalised Gaussian quaternions."""
    U = np.empty((len(sd), depth, n, 2, 2), complex)
    for b, s in enumerate(sd):
        q = rng_of(s, b"haar-local").standard_normal((depth, n, 4)); q /= np.linalg.norm(q, axis=-1, keepdims=True); w, x, y, z = np.moveaxis(q, -1, 0)
        U[b, ..., 0, 0], U[b, ..., 0, 1], U[b, ..., 1, 0], U[b, ..., 1, 1] = w - 1j*z, -y - 1j*x, y - 1j*x, w + 1j*z
    return U
