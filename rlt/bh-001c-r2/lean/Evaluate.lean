/- Runs the contributed Lean circuit on published generators, starting from |0…0⟩, and prints the exact
   amplitudes, the scale of the theorem, and the exact squared norm. States are tabulated between gates. -/
import PublishedCircuitUnitarity
open PublishedCircuit
instance : Inhabited GaussInt := ⟨⟨0, 0⟩⟩
def m : Nat := MM
def depth : Nat := LL
def raw : Array (Int × Int × Int) := #[GENS]
def gen (l k : Nat) : Generator := let g := raw[l * (2 * m) + k]!; ⟨8192, g.1, g.2.1, g.2.2⟩
def label (x : Nat) : Reg (2 * m) := fun i => x.testBit (2 * m - 1 - i.val)
def index (b : Reg (2 * m)) : Nat := (List.finRange (2 * m)).foldl (fun a i => 2 * a + (b i).toNat) 0
def step (t : Array GaussInt) (g : ScaledGate (2 * m)) : Array GaussInt :=
  (Array.range (2 ^ (2 * m))).map fun x => g.gate.apply (fun b => t[index b]!) (label x)
def main : IO Unit := do
  let C := publishedCircuit m gen depth
  let t := C.foldl step ((Array.range (2 ^ (2 * m))).map fun x => if x = 0 then ⟨1, 0⟩ else ⟨0, 0⟩)
  IO.println s!"scale {publishedScale m gen depth}"
  IO.println s!"norm {t.foldl (fun a z => a + z.re * z.re + z.im * z.im) 0}"
  IO.println s!"gates {C.length}"
  for z in t do IO.println s!"{z.re} {z.im}"
