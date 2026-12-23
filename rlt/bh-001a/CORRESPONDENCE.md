# Correspondence: what each layer establishes

| Topic | Written claim | Kernel-checked | Measured | Interpretation or assumption |
|---|---|---|---|---|
| Gate R | Unitary, satisfies YBE | Upstream Thms 10–11 on √2·R; RLT `R_ybe` | Residual 0 in integers | Calling it "topological" refers to the braid relation alone |
| R and Clifford gates | "Non-Clifford-compatible" | RLT `R_is_clifford`, `R_locally_equivalent_CNOT` show the opposite | Paulis map to Paulis; invariants equal CNOT's | – |
| One Cayley step | U†U = 1, det U = 1 over ℚ³ | Upstream Thm 13 | – | – |
| Any number of steps | "By induction via Theorem 13" | RLT `composed_unitary`; not upstream | Exact to T = 1000 | – |
| Whole circuit | "Exact global unitarity" | None. Gate results are not composed on n qubits | Full 1024×1024 matrix unitary to 1.5e-14 (fp64); exact norm for one seed | Exactness is in ℤ[i] with one factor 1/√2 per R gate, so the circuit is outside ℚ[i] |
| Page curve | R² = 0.999987 | None | Reproduced | A static cut sweep of a random-circuit state. It involves no evaporation, as the paper says |
| Role of the YBE | Broken globally by local layers (paper, sec. 5.1) | None | 0 places in the circuit where a braid move applies | – |
| 40-core curve | R² = 0.9822 | Thm 18: 77367 > 573·T for T ≤ 135 | Reproduced from formulas | Entropy after t = 0.5 is assigned from the reference curve |
| Norm preservation | Table 5, row 17 | Absent from Thm 17 | – | – |
| det C(A₈) = 9 | Explicit 8×8 matrix | Recurrence value only | 9 | – |
