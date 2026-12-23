/- Negative controls for the axiom audit. Every theorem here must be flagged except `honest`. -/
namespace Controls
axiom hidden : False
axiom Fake.propext : (0 : Nat) = 1
axiom propext2 : (0 : Nat) = 1
theorem uses_hidden : (1 : Nat) = 2 := hidden.elim
theorem uses_lookalike_namespace : (0 : Nat) = 1 := Fake.propext
theorem uses_lookalike_suffix : (0 : Nat) = 1 := propext2
theorem uses_sorry : (1 : Nat) = 2 := sorry
theorem uses_native : 10 * 10 = 100 := by native_decide
theorem uses_allowed_but_unregistered : ∀ p : Prop, p ∨ ¬p := Classical.em
theorem honest : 1 + 1 = 2 := rfl
end Controls
#print axioms Controls.uses_hidden
#print axioms Controls.uses_lookalike_namespace
#print axioms Controls.uses_lookalike_suffix
#print axioms Controls.uses_sorry
#print axioms Controls.uses_native
#print axioms Controls.uses_allowed_but_unregistered
#print axioms Controls.honest
