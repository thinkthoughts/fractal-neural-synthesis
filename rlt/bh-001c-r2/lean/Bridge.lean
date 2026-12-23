/- Correspondence with the Lean source released with Paper 7 v6.0. Imports both files and proves that
   the contributed definitions are the published ones. RLT evidence only; outside the PR. -/
import BlackHoleV6
import PublishedCircuitUnitarity
namespace Bridge
open PublishedCircuit
abbrev Up := BlackHoleV6.YangBaxter.GaussInt
def conv (z : Up) : GaussInt := ⟨z.re, z.im⟩
def ix (s t : Bool) : Fin 4 := ⟨2 * s.toNat + t.toNat, by cases s <;> cases t <;> decide⟩
/-- The gate is `R_int` of Theorem 10, with qubit order (first, second) = (high bit, low bit). -/
theorem gate_is_published (s s' t t' : Bool) : R_int s s' t t' = ⟨BlackHoleV6.YangBaxter.R_int (ix s s') (ix t t'), 0⟩ := by
  cases s <;> cases s' <;> cases t <;> cases t' <;> decide
theorem D_is_published (g : Generator) : g.D = BlackHoleV6.YangBaxter.cayleyD g.q g.a g.b g.c := rfl
/-- The rotation has the four entries of Theorem 13. -/
theorem rotation_is_published (g : Generator) :
    g.rotation false false = conv (BlackHoleV6.YangBaxter.cayley00 g.q g.a g.b g.c) ∧
    g.rotation false true = conv (BlackHoleV6.YangBaxter.cayley01 g.q g.a g.b g.c) ∧
    g.rotation true false = conv (BlackHoleV6.YangBaxter.cayley10 g.q g.a g.b g.c) ∧
    g.rotation true true = conv (BlackHoleV6.YangBaxter.cayley11 g.q g.a g.b g.c) := ⟨rfl, rfl, rfl, rfl⟩
end Bridge
#print axioms Bridge.gate_is_published
#print axioms Bridge.D_is_published
#print axioms Bridge.rotation_is_published
