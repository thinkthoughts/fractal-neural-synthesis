/- Evaluates the Lean circuit of `published_unitary` on published generators (n = 4, two layers,
   stored as amplitude tables between gates) and prints every amplitude and the scale. -/
import RltBh001b
open RltBh001b
def gens : List (Int × Int × Int) := GENS
def gen (l q : Nat) : Gen := let g := gens.getD (4 * l + q) (0, 0, 0); ⟨8192, g.1, g.2.1, g.2.2⟩
def all : List (Reg 4) := (List.range 16).map fun k i => k.testBit (3 - i.val)
def key (b : Reg 4) : Nat := (List.finRange 4).foldl (fun a i => 2 * a + (b i).toNat) 0
def ofArr (t : Array G) : State 4 := fun b => t.getD (key b) (0, 0)
def step (t : Array G) (u : UGate 4) : Array G := (all.map (u.g.app (ofArr t))).toArray
def zero : Array G := (all.map fun b => if key b = 0 then (1, 0) else (0, 0)).toArray
def C := published 4 2 gen
#eval (C.foldl step zero).toList.map (fun z => s!"{z.1} {z.2}") |>.toString
#eval scale C
