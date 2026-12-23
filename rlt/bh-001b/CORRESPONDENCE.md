# Three gates that must be kept apart

All three have the same entangling power. They differ in whether they satisfy the braid form of the YBE.

| Object | Definition | YBE | κ | Lean |
|---|---|---|---|---|
| Bare CNOT | The permutation matrix | Fails | 0 | `bare_CNOT_not_ybe` |
| Locally dressed CNOT | CNOT with one-qubit gates around it | Depends on the dressing. One choice gives R exactly | Depends on the dressing | `dressed_eq_R` |
| Braid-compatible generator | exp(iπ/4 P⊗Q) with P ≠ Q, for example R (Y⊗X) or Z⊗X | Holds | 0 | `pauli_ybe_iff` |

**Local equivalence does not preserve the YBE.** `local_equivalence_not_ybe_preserving` gives the example in one statement:
exp(iπ/4 Z⊗X) satisfies the equation, CNOT does not, and they differ by one-qubit gates only.

So the 001A result "R is CNOT up to one-qubit gates" supports one conclusion and rules out none of the other:

- It shows that the two circuit families produce the same states once local gates are free (`circuit_local_equivalence`).
- It says nothing about CNOT satisfying the braid equation. CNOT fails it.

**The YBE and anticommutation are different properties.** For Pauli generators at π/4 they coincide (`pauli_ybe_iff`, `pauli_anti_iff`). Elsewhere they separate:

| | YBE holds | YBE fails |
|---|---|---|
| Neighbours anticommute | R | Same generator at tan θ = 1/2 (`anticommuting_without_ybe`) |
| Neighbours do not anticommute | iSWAP (`ybe_without_anticommuting`) | Z⊗Z generator, CZ |

κ extends "neighbours anticommute" to dressed gates by carrying each axis through the dressing. This is a definition used for
measurement. It is outside the Lean file.

| Statement | Kernel-checked | Measured | Interpretation |
|---|---|---|---|
| Published circuit is unitary | Yes, for all sizes and depths, denominators cleared | n = 10 matrix (001A) | – |
| Circuits with R equal circuits with dressed CNOT | Yes, up to a scalar | 16 published seeds (001A) | – |
| κ predicts entropy | No | n = 10, R² = 0.913 | Suggests the mechanism is non-commuting successive gates |
| YBE implies κ = 0 in the CNOT class | Pauli axes only | 300 of 300 solutions | Conjecture |
