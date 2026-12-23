/-
RLT-BH-001A: independent Lean statements. Core Lean 4.21.0 only, no imports, no upstream code.
Matrices are written out as lists so each statement can be read against Paper 7 v6.0, Eq. (yb_matrix).
-/
namespace RltBh001a

/-- Gaussian integer (re, im). -/
abbrev G := Int × Int
def gadd (x y : G) : G := (x.1 + y.1, x.2 + y.2)
def gmul (x y : G) : G := (x.1 * y.1 - x.2 * y.2, x.1 * y.2 + x.2 * y.1)

abbrev M := List (List G)
def re (A : List (List Int)) : M := A.map (·.map (fun x => (x, 0)))
def col (B : M) (j : Nat) : List G := B.map (fun r => r.getD j (0, 0))
def dot (u v : List G) : G := (List.zipWith gmul u v).foldl gadd (0, 0)
def mul (A B : M) : M := A.map (fun r => (List.range (B.headD []).length).map (fun j => dot r (col B j)))
def scale (c : G) (A : M) : M := A.map (·.map (gmul c))
def madd (A B : M) : M := List.zipWith (List.zipWith gadd) A B
def kron (A B : M) : M := A.flatMap (fun ra => B.map (fun rb => ra.flatMap (fun a => rb.map (gmul a))))
def tr (A : M) : M := (List.range (A.headD []).length).map (col A)

def I2 : M := re [[1, 0], [0, 1]]
def X : M := re [[0, 1], [1, 0]]
def Z : M := re [[1, 0], [0, -1]]
def Y : M := [[(0, 0), (0, -1)], [(0, 1), (0, 0)]]
/-- sqrt 2 times the upstream gate R. -/
def R : M := re [[1, 0, 0, 1], [0, 1, 1, 0], [0, -1, 1, 0], [-1, 0, 0, 1]]
def CNOT : M := re [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]]

/-- Braid form of the Yang–Baxter equation on three qubits. -/
def YBE (A : M) : Prop :=
  mul (mul (kron A I2) (kron I2 A)) (kron A I2) = mul (mul (kron I2 A) (kron A I2)) (kron I2 A)
instance (A : M) : Decidable (YBE A) := inferInstanceAs (Decidable (_ = _))

theorem R_ybe : YBE R := by decide
/-- Negative control: the upstream control gate fails the YBE. -/
theorem CNOT_not_ybe : ¬ YBE CNOT := by decide

/-- R = (1 + i Y⊗X)/sqrt 2, that is exp(iπ/4 Y⊗X). -/
theorem R_is_pauli_rotation : R = madd (kron I2 I2) (scale (0, 1) (kron Y X)) := by decide

/-- R is a Clifford gate: conjugation sends the four Pauli generators to signed Pauli strings.
    (R is real, so its adjoint is its transpose; the factor 2 clears the two factors 1/sqrt 2.) -/
theorem R_is_clifford :
    mul (mul R (kron X I2)) (tr R) = scale (2, 0) (kron Z X) ∧
    mul (mul R (kron Z I2)) (tr R) = scale (-2, 0) (kron X X) ∧
    mul (mul R (kron I2 X)) (tr R) = scale (2, 0) (kron I2 X) ∧
    mul (mul R (kron I2 Z)) (tr R) = scale (2, 0) (kron Y Y) := by decide

/-- (1 + iP), sqrt 2 times the one-qubit unitary exp(iπ/4 P). -/
def rot (P : M) : M := madd I2 (scale (0, 1) P)
def rotInv (P : M) : M := madd I2 (scale (0, -1) P)

/-- R equals CNOT up to one-qubit gates and a scalar:
    (rot X · rot Z ⊗ rot X) · CNOT · (rotInv X ⊗ 1) = (2+2i) · sqrt 2 R. -/
theorem R_locally_equivalent_CNOT :
    mul (mul (kron (mul (rot X) (rot Z)) (rot X)) CNOT) (kron (rotInv X) I2) = scale (2, 2) R := by decide
/-- The factors above really are unitary up to the scalar 2. -/
theorem rot_unitary :
    mul (rot X) (rotInv X) = scale (2, 0) I2 ∧ mul (rot Z) (rotInv Z) = scale (2, 0) I2 := by decide

/-! Exact unitarity of a whole product of Cayley steps, for every length.
    Upstream Theorem 13 covers one step. A step with integer generator (q,a,b,c) is
    U = w − i(xX + yY + zZ) with (w,x,y,z) = (q²−r, 2qa, 2qb, 2qc) and denominator q²+r. -/
structure Q where
  (w x y z : Int)
def Q.mul (p q : Q) : Q :=
  ⟨p.w*q.w - p.x*q.x - p.y*q.y - p.z*q.z, p.w*q.x + p.x*q.w + p.y*q.z - p.z*q.y,
   p.w*q.y + p.y*q.w + p.z*q.x - p.x*q.z, p.w*q.z + p.z*q.w + p.x*q.y - p.y*q.x⟩
def Q.normSq (p : Q) : Int := p.w*p.w + p.x*p.x + p.y*p.y + p.z*p.z
structure Gen where
  (q a b c : Int)
def Gen.step (g : Gen) : Q :=
  ⟨g.q*g.q - (g.a*g.a + g.b*g.b + g.c*g.c), 2*g.q*g.a, 2*g.q*g.b, 2*g.q*g.c⟩
def Gen.den (g : Gen) : Int := g.q*g.q + (g.a*g.a + g.b*g.b + g.c*g.c)

theorem normSq_mul (p q : Q) : (p.mul q).normSq = p.normSq * q.normSq := by
  simp only [Q.mul, Q.normSq]; grind
theorem step_normSq (g : Gen) : g.step.normSq = g.den * g.den := by
  simp only [Gen.step, Gen.den, Q.normSq]; grind

/-- 2×2 matrix of a quaternion, as in Eq. (cayley_su2) after clearing denominators. -/
def Q.mat (p : Q) : M := [[(p.w, -p.z), (-p.y, -p.x)], [(p.y, -p.x), (p.w, p.z)]]
def Q.adj (p : Q) : M := [[(p.w, p.z), (p.y, p.x)], [(-p.y, p.x), (p.w, -p.z)]]
theorem mat_mul (p q : Q) : (p.mul q).mat = RltBh001a.mul p.mat q.mat := by
  simp [Q.mat, Q.mul, RltBh001a.mul, dot, col, gadd, gmul, List.range, List.range.loop]; grind
theorem adj_mul_mat (p : Q) : RltBh001a.mul p.adj p.mat = [[(p.normSq, 0), (0, 0)], [(0, 0), (p.normSq, 0)]] := by
  simp [Q.mat, Q.adj, Q.normSq, RltBh001a.mul, dot, col, gadd, gmul, List.range, List.range.loop]; grind

def prod : List Gen → Q
  | [] => ⟨1, 0, 0, 0⟩
  | g :: l => g.step.mul (prod l)
def den : List Gen → Int
  | [] => 1
  | g :: l => g.den * den l

/-- U†U = D² · 1 for a product of any number of rational Cayley steps, with D the product
    of the step denominators. -/
theorem composed_unitary (l : List Gen) :
    RltBh001a.mul (prod l).adj (prod l).mat = [[(den l * den l, 0), (0, 0)], [(0, 0), (den l * den l, 0)]] := by
  have h : (prod l).normSq = den l * den l := by
    induction l with
    | nil => decide
    | cons g l ih => rw [prod, normSq_mul, step_normSq, ih, den]; grind
  rw [adj_mul_mat, h]

end RltBh001a

#print axioms RltBh001a.R_ybe
#print axioms RltBh001a.CNOT_not_ybe
#print axioms RltBh001a.R_is_pauli_rotation
#print axioms RltBh001a.R_is_clifford
#print axioms RltBh001a.R_locally_equivalent_CNOT
#print axioms RltBh001a.rot_unitary
#print axioms RltBh001a.mat_mul
#print axioms RltBh001a.composed_unitary
