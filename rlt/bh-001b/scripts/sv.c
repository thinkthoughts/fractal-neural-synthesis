/* RLT-BH-001B state-vector kernel. Brickwork on n qubits (n even), qubit 0 most significant.
   Each layer fuses the one-qubit gates into the two-qubit gate: M = G (U_a x U_b).
   loc: B*depth*n*4 complex, G: 16 complex, st: B*2^n complex (in/out), layers [l0,l1). */
#include <complex.h>
#include <stddef.h>
typedef double complex C;
static void two(C *restrict s, size_t N, size_t sa, size_t sb, const C *m) {
  size_t lo = sa < sb ? sa : sb, hi = sa < sb ? sb : sa;
  for (size_t i = 0; i < N; i += 2 * hi) for (size_t j = i; j < i + hi; j += 2 * lo) for (size_t k = j; k < j + lo; k++) {
    C a = s[k], b = s[k + sb], c = s[k + sa], d = s[k + sa + sb];
    s[k]           = m[0]*a + m[1]*b + m[2]*c + m[3]*d;
    s[k + sb]      = m[4]*a + m[5]*b + m[6]*c + m[7]*d;
    s[k + sa]      = m[8]*a + m[9]*b + m[10]*c + m[11]*d;
    s[k + sa + sb] = m[12]*a + m[13]*b + m[14]*c + m[15]*d;
  }
}
void evolve(int n, int B, int depth, int l0, int l1, const C *loc, const C *G, C *st) {
  size_t N = (size_t)1 << n;
  for (int b = 0; b < B; b++) for (int l = l0; l < l1; l++) for (int q = l % 2; q < n; q += 2) {
    int p = (q + 1) % n;
    const C *u = loc + (((size_t)b * depth + l) * n + q) * 4, *v = loc + (((size_t)b * depth + l) * n + p) * 4;
    C m[16];
    for (int r = 0; r < 4; r++) for (int c = 0; c < 4; c++) {
      C x = 0; for (int k = 0; k < 4; k++) x += G[4*r + k] * u[2*(k >> 1) + (c >> 1)] * v[2*(k & 1) + (c & 1)];
      m[4*r + c] = x;
    }
    two(st + b * N, N, (size_t)1 << (n - 1 - q), (size_t)1 << (n - 1 - p), m);
  }
}
