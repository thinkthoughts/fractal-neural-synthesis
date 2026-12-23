/- Negative controls. Each wrong version of the statement is proved FALSE, so the contributed
   scales are forced. RLT evidence only; outside the PR. -/
import PublishedCircuitUnitarity
namespace Refutations
open PublishedCircuit PublishedCircuit.GaussInt
/-- Normalization: treating R_int as already normalized (scale 1) is false. -/
theorem R_scale_one_false : ¬ Unitary4 1 R_int := by unfold Unitary4; decide
/-- Gate scaling: scale 4 = 2² for R_int is false. -/
theorem R_scale_four_false : ¬ Unitary4 4 R_int := by unfold Unitary4; decide
/-- Normalization: scale D in place of D² is false for the rotation. -/
theorem rotation_scale_D_false : ¬ ∀ g : Generator, Unitary2 g.D g.rotation := by
  intro h; have := h ⟨1, 1, 0, 0⟩ false false; revert this; decide
def gen1 : Nat → Nat → Generator := fun _ _ => ⟨1, 1, 0, 0⟩
def zero (n : Nat) : State n := fun b => if ∀ i, b i = false then ⟨1, 0⟩ else ⟨0, 0⟩
def lhs (m L : Nat) : GaussInt :=
  inner (run (gates (publishedCircuit m gen1 L)) (zero (2 * m))) (run (gates (publishedCircuit m gen1 L)) (zero (2 * m)))
/-- The true value on two qubits and one layer: D⁴·2 = 32 with D = 2. -/
theorem one_layer_value : lhs 1 1 = ⟨32, 0⟩ ∧ publishedScale 1 gen1 1 = 32 := by decide
/-- Composition: adding the gate scales (4 + 4 + 2) in place of multiplying is false. -/
theorem sum_of_scales_false : ¬ (lhs 1 1 = mul (ofInt (4 + 4 + 2)) (inner (zero 2) (zero 2))) := by decide
/-- Composition: leaving out the R gate's factor 2 is false. -/
theorem missing_gate_factor_false : ¬ (lhs 1 1 = mul (ofInt (4 * 4)) (inner (zero 2) (zero 2))) := by decide
/-- CNOT, a two-qubit gate with scale 1. -/
def cnot : Mat4 := fun s s' t t' => if s = t ∧ s' = xor t t' then ⟨1, 0⟩ else ⟨0, 0⟩
theorem cnot_unitary : Unitary4 1 cnot := by unfold Unitary4; decide
/-- Composition: the general theorem needs i ≠ j. CNOT with control = target breaks the identity.
    (R_int happens to survive this degenerate use, so CNOT is the witness.) -/
theorem equal_qubits_false :
    ¬ ∀ ψ φ : State 1, inner (apply2 cnot 0 0 ψ) (apply2 cnot 0 0 φ) = mul (ofInt 1) (inner ψ φ) := by
  intro h; have := h (zero 1) (zero 1); revert this; decide
/-- Composition: a non-unitary gate is excluded. diag(1, 0) has no scale at all. -/
theorem projector_has_no_scale : ¬ ∃ s, Unitary2 s (fun x y => if x = false ∧ y = false then ⟨1, 0⟩ else ⟨0, 0⟩) := by
  intro ⟨s, h⟩
  have h0 := congrArg GaussInt.re (h false false); have h1 := congrArg GaussInt.re (h true true)
  simp [sumBit, add, mul, conj, ofInt] at h0 h1
  omega
end Refutations
#print axioms Refutations.R_scale_one_false
#print axioms Refutations.R_scale_four_false
#print axioms Refutations.rotation_scale_D_false
#print axioms Refutations.one_layer_value
#print axioms Refutations.sum_of_scales_false
#print axioms Refutations.missing_gate_factor_false
#print axioms Refutations.cnot_unitary
#print axioms Refutations.equal_qubits_false
#print axioms Refutations.projector_has_no_scale
