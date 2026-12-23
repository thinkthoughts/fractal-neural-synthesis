/-
RLT-BH-001B, part B2. Core Lean 4.21.0, no imports, no upstream code.

Part 1  n-qubit registers, gates and circuits over the Gaussian integers.
Part 2  Every circuit of scaled-unitary gates preserves inner products up to an explicit integer factor.
Part 3  Whole circuits: Yang–Baxter gate = locally dressed CNOT, gate by gate.
Part 4  The published brickwork, for every register size, depth and integer generator.
Part 5  Three different objects: bare CNOT, dressed CNOT, braid-compatible generator.
-/
namespace RltBh001b

/-! ## Part 1 -/
/-- Gaussian integer (re, im). -/
abbrev G := Int × Int
def gadd (x y : G) : G := (x.1 + y.1, x.2 + y.2)
def gmul (x y : G) : G := (x.1 * y.1 - x.2 * y.2, x.1 * y.2 + x.2 * y.1)
def conj (x : G) : G := (x.1, -x.2)
def int (d : Int) : G := (d, 0)

/-- Computational basis labels of n qubits, and unnormalised states. -/
abbrev Reg (n : Nat) := Fin n → Bool
abbrev State (n : Nat) := Reg n → G
abbrev M2 := Bool → Bool → G
/-- `m s₁ s₂ t₁ t₂` is the entry in row (s₁,s₂), column (t₁,t₂). -/
abbrev M4 := Bool → Bool → Bool → Bool → G

def upd (b : Reg n) (i : Fin n) (s : Bool) : Reg n := fun k => if k = i then s else b k
def sB (f : Bool → G) : G := gadd (f false) (f true)
def ap1 (m : M2) (i : Fin n) (ψ : State n) : State n := fun b => sB fun t => gmul (m (b i) t) (ψ (upd b i t))
def ap2 (m : M4) (i j : Fin n) (ψ : State n) : State n := fun b =>
  sB fun s => sB fun t => gmul (m (b i) (b j) s t) (ψ (upd (upd b i s) j t))

/-- Sum over all 2ⁿ basis labels, and the inner product. -/
def cons (s : Bool) (b : Reg n) : Reg (n + 1) := fun k => Fin.cases s b k
def sumR : (n : Nat) → (Reg n → G) → G
  | 0, F => F (fun k => k.elim0)
  | n + 1, F => sB fun s => sumR n fun b => F (cons s b)
def inner (ψ φ : State n) : G := sumR n fun b => gmul (conj (ψ b)) (φ b)

inductive Gate (n : Nat) where
  | one (i : Fin n) (m : M2)
  | two (i j : Fin n) (m : M4)
def Gate.app : Gate n → State n → State n
  | .one i m => ap1 m i
  | .two i j m => ap2 m i j
def run : List (Gate n) → State n → State n
  | [], ψ => ψ
  | g :: C, ψ => run C (g.app ψ)

/-- m†m = d·1 for one- and two-qubit matrices. -/
def Unit2 (d : Int) (m : M2) : Prop :=
  ∀ s t, sB (fun r => gmul (conj (m r s)) (m r t)) = if s = t then int d else (0, 0)
def Unit4 (d : Int) (m : M4) : Prop :=
  ∀ s s' t t', sB (fun r => sB fun r' => gmul (conj (m r r' s s')) (m r r' t t')) = if s = t ∧ s' = t' then int d else (0, 0)
def Gate.Ok (d : Int) : Gate n → Prop
  | .one _ m => Unit2 d m
  | .two i j m => i ≠ j ∧ Unit4 d m

/-! ## Part 2 -/
theorem upd_same (b : Reg n) (i s) : upd b i s i = s := by simp [upd]
theorem upd_other (b : Reg n) {i k} (s) (h : k ≠ i) : upd b i s k = b k := by simp [upd, h]
theorem upd_upd (b : Reg n) (i s t) : upd (upd b i s) i t = upd b i t := by
  funext k; simp only [upd]; split <;> rfl
theorem upd_self (b : Reg n) (i) : upd b i (b i) = b := by
  funext k; simp only [upd]; split <;> simp_all
theorem upd_comm (b : Reg n) {i j} (h : i ≠ j) (s t) : upd (upd b i s) j t = upd (upd b j t) i s := by
  funext k; simp only [upd]; split <;> split <;> simp_all
theorem upd_left (b : Reg n) {i j} (h : i ≠ j) (s t) : upd (upd b i s) j t i = s := by
  rw [upd_other _ _ h, upd_same]
theorem upd3 (b : Reg n) {i j} (h : i ≠ j) (s t u) : upd (upd (upd b i s) j t) i u = upd (upd b i u) j t := by
  rw [← upd_comm _ h, upd_upd]

theorem gadd_comm (x y : G) : gadd x y = gadd y x := by simp [gadd, Int.add_comm]
theorem gadd4 (a b c d : G) : gadd (gadd a b) (gadd c d) = gadd (gadd a c) (gadd b d) := by
  simp only [gadd]; ext <;> simp <;> omega
theorem gmul_gadd (c x y : G) : gmul c (gadd x y) = gadd (gmul c x) (gmul c y) := by
  simp only [gadd, gmul]; ext <;> simp <;> grind
theorem gadd_gmul (c x y : G) : gmul (gadd x y) c = gadd (gmul x c) (gmul y c) := by
  simp only [gadd, gmul]; ext <;> simp <;> grind
theorem gmul_assoc (x y z : G) : gmul (gmul x y) z = gmul x (gmul y z) := by
  simp only [gmul]; ext <;> simp <;> grind
theorem gmul_comm (x y : G) : gmul x y = gmul y x := by
  simp only [gmul]; ext <;> simp <;> grind
theorem gmul_left (x y z : G) : gmul x (gmul y z) = gmul y (gmul x z) := by
  rw [← gmul_assoc, gmul_comm x y, gmul_assoc]
theorem conj_gadd (x y : G) : conj (gadd x y) = gadd (conj x) (conj y) := by
  simp only [conj, gadd]; ext <;> simp <;> omega
theorem conj_gmul (x y : G) : conj (gmul x y) = gmul (conj x) (conj y) := by
  simp only [conj, gmul]; ext <;> simp <;> grind
theorem conj_conj (x : G) : conj (conj x) = x := by simp [conj]

theorem sB_congr {f g : Bool → G} (h : ∀ t, f t = g t) : sB f = sB g := by simp only [sB, h]
theorem sB_mul (c : G) (f : Bool → G) : gmul c (sB f) = sB fun t => gmul c (f t) := by simp only [sB, gmul_gadd]
theorem mul_sB (c : G) (f : Bool → G) : gmul (sB f) c = sB fun t => gmul (f t) c := by simp only [sB, gadd_gmul]
theorem conj_sB (f : Bool → G) : conj (sB f) = sB fun t => conj (f t) := by simp only [sB, conj_gadd]
theorem sB_comm (f : Bool → Bool → G) : (sB fun s => sB fun t => f s t) = sB fun t => sB fun s => f s t := by
  simp only [sB, gadd4 (f false false)]

theorem sumR_congr {F H : Reg n → G} (h : ∀ b, F b = H b) : sumR n F = sumR n H := by rw [funext h]
theorem sumR_add : (n : Nat) → (F H : Reg n → G) → sumR n (fun b => gadd (F b) (H b)) = gadd (sumR n F) (sumR n H)
  | 0, _, _ => rfl
  | n + 1, F, H => by simp only [sumR, sB, sumR_add n, gadd4]
theorem sumR_mul (c : G) : (n : Nat) → (F : Reg n → G) → sumR n (fun b => gmul c (F b)) = gmul c (sumR n F)
  | 0, _ => rfl
  | n + 1, F => by simp only [sumR, sB, sumR_mul c n, gmul_gadd]
theorem sumR_sB (F : Reg n → Bool → G) : sumR n (fun b => sB (F b)) = sB fun t => sumR n fun b => F b t := by
  simp only [sB, sumR_add]

theorem upd_cons_zero (s t : Bool) (b : Reg n) : upd (cons s b) 0 t = cons t b := by
  funext k; refine Fin.cases ?_ (fun k => ?_) k
  · simp [upd, cons]
  · simp only [upd, cons, Fin.cases_succ]; exact if_neg (Fin.succ_ne_zero k)
theorem upd_cons_succ (s t : Bool) (b : Reg n) (i : Fin n) : upd (cons s b) i.succ t = cons s (upd b i t) := by
  funext k; refine Fin.cases ?_ (fun k => ?_) k
  · simp [upd, cons, (Fin.succ_ne_zero i).symm]
  · simp [upd, cons, Fin.succ_inj]

/-- Summing over a label and a replacement value of qubit i is symmetric. -/
theorem sum_swap : (n : Nat) → (i : Fin n) → (g : Reg n → Reg n → G) →
    sumR n (fun b => sB fun t => g b (upd b i t)) = sumR n (fun b => sB fun t => g (upd b i t) b)
  | n + 1, i, g => by
    refine Fin.cases ?_ (fun i => ?_) i
    · simp only [sumR, upd_cons_zero, sumR_sB]
      exact sB_comm _
    · simp only [sumR, upd_cons_succ]
      exact sB_congr fun s => sum_swap n i fun b c => g (cons s b) (cons s c)

def adj2 (m : M2) : M2 := fun s t => conj (m t s)
def adj4 (m : M4) : M4 := fun s s' t t' => conj (m t t' s s')

theorem inner_ap1 (m : M2) (i : Fin n) (ψ φ : State n) : inner (ap1 m i ψ) φ = inner ψ (ap1 (adj2 m) i φ) := by
  have h := sum_swap n i fun b c => gmul (gmul (conj (m (b i) (c i))) (conj (ψ c))) (φ b)
  simp only [upd_same] at h
  simp only [inner, ap1, conj_sB, conj_gmul, mul_sB, sB_mul, adj2, h]
  exact sumR_congr fun b => sB_congr fun t => by rw [gmul_comm (conj _) (conj _), gmul_assoc]

theorem inner_ap2 (m : M4) {i j : Fin n} (hij : i ≠ j) (ψ φ : State n) :
    inner (ap2 m i j ψ) φ = inner ψ (ap2 (adj4 m) i j φ) := by
  let g : Reg n → Reg n → G := fun b c => gmul (gmul (conj (m (b i) (b j) (c i) (c j))) (conj (ψ c))) (φ b)
  have h1 := sum_swap n i fun b c => sB fun t => g b (upd c j t)
  have h2 : ∀ s, _ := fun s => sum_swap n j fun b c => g (upd b i s) c
  have e1 : inner (ap2 m i j ψ) φ = sumR n fun b => sB fun s => sB fun t => g b (upd (upd b i s) j t) := by
    simp only [inner, ap2, conj_sB, conj_gmul, mul_sB, g, upd_same, upd_other _ _ hij]
  have e2 : inner ψ (ap2 (adj4 m) i j φ) = sumR n fun b => sB fun s => sB fun t => g (upd (upd b j t) i s) b := by
    simp only [inner, ap2, sB_mul, adj4, g, ← upd_comm _ hij, upd_left _ hij, upd_same]
    exact sumR_congr fun b => sB_congr fun s => sB_congr fun t => by rw [gmul_comm (conj (m _ _ _ _)) (conj (ψ b)), gmul_assoc]
  rw [e1, h1, sumR_sB, e2, sumR_sB]
  exact sB_congr h2

theorem ap1_adj {m : M2} {d} (h : Unit2 d m) (i : Fin n) (ψ : State n) :
    ap1 (adj2 m) i (ap1 m i ψ) = fun b => gmul (int d) (ψ b) := by
  funext b
  have h0 := h (b i) false
  have h1 := h (b i) true
  have hb := upd_self b i
  simp only [ap1, upd_same, upd_upd, adj2, sB] at *
  have key : ∀ a b' c e x y : G, gadd (gmul a (gadd (gmul b' x) (gmul c y))) (gmul e (gadd (gmul b' x) (gmul c y)))
      = gadd (gmul (gadd (gmul a b') (gmul e b')) x) (gmul (gadd (gmul a c) (gmul e c)) y) := by
    intro a b' c e x y; simp only [gadd, gmul]; ext <;> simp <;> grind
  have key2 : ∀ a b0 c0 b1 c1 e x y : G, gadd (gmul a (gadd (gmul b0 x) (gmul c0 y))) (gmul e (gadd (gmul b1 x) (gmul c1 y)))
      = gadd (gmul (gadd (gmul a b0) (gmul e b1)) x) (gmul (gadd (gmul a c0) (gmul e c1)) y) := by
    intro a b0 c0 b1 c1 e x y; simp only [gadd, gmul]; ext <;> simp <;> grind
  rw [key2, h0, h1]
  cases hbi : b i <;> rw [hbi] at hb <;> simp [hb, gadd, gmul, int]

theorem ap2_adj {m : M4} {d} (h : Unit4 d m) {i j : Fin n} (hij : i ≠ j) (ψ : State n) :
    ap2 (adj4 m) i j (ap2 m i j ψ) = fun b => gmul (int d) (ψ b) := by
  funext b
  have hb : upd (upd b i (b i)) j (b j) = b := by rw [upd_self, upd_self]
  have H := h (b i) (b j)
  -- collect the coefficient of each of the four amplitudes
  have step : ap2 (adj4 m) i j (ap2 m i j ψ) b = sB fun t => sB fun t' =>
      gmul (sB fun r => sB fun r' => gmul (conj (m r r' (b i) (b j))) (m r r' t t')) (ψ (upd (upd b i t) j t')) := by
    simp only [ap2, adj4, upd_same, upd_other _ _ hij, upd3 _ hij, upd_upd, sB]
    simp only [gadd, gmul]; ext <;> simp <;> grind
  rw [step]
  simp only [H]
  cases hi : b i <;> cases hj : b j <;> rw [hi, hj] at hb <;> simp [sB, hb, gadd, gmul, int]

theorem inner_smul (d : Int) (ψ φ : State n) : inner ψ (fun b => gmul (int d) (φ b)) = gmul (int d) (inner ψ φ) := by
  simp only [inner, gmul_left _ (int d), sumR_mul]

theorem Gate.isometry {g : Gate n} {d} (h : g.Ok d) (ψ φ : State n) :
    inner (g.app ψ) (g.app φ) = gmul (int d) (inner ψ φ) := by
  cases g with
  | one i m => rw [Gate.app, inner_ap1, ap1_adj h, inner_smul]
  | two i j m => rw [Gate.app, inner_ap2 m h.1, ap2_adj h.2 h.1, inner_smul]

/-- A gate together with its scale and the proof that it is unitary up to that scale. -/
structure UGate (n : Nat) where
  g : Gate n
  d : Int
  ok : g.Ok d
def scale (C : List (UGate n)) : Int := (C.map (·.d)).foldr (· * ·) 1

/-- COMPOSED-CIRCUIT UNITARITY. For every register size and every gate list,
    ⟨Cψ, Cφ⟩ = (product of the gate scales) · ⟨ψ, φ⟩. -/
theorem circuit_unitary (C : List (UGate n)) (ψ φ : State n) :
    inner (run (C.map (·.g)) ψ) (run (C.map (·.g)) φ) = gmul (int (scale C)) (inner ψ φ) := by
  induction C generalizing ψ φ with
  | nil => simp [run, scale, int, gmul]
  | cons g C ih =>
    simp only [List.map, run, ih, Gate.isometry g.ok, scale, List.foldr]
    simp only [int, gmul]; ext <;> simp <;> grind

/-! ## Part 3 -/
def ofRows (r : List (List G)) : M4 := fun s s' t t' => (r.getD (2 * s.toNat + s'.toNat) []).getD (2 * t.toNat + t'.toNat) (0, 0)
def ofRows2 (r : List (List G)) : M2 := fun s t => (r.getD s.toNat []).getD t.toNat (0, 0)
def re (r : List (List Int)) : List (List G) := r.map fun row => row.map fun x => (x, 0)
/-- √2 times the published gate R. -/
def Rm : M4 := ofRows (re [[1, 0, 0, 1], [0, 1, 1, 0], [0, -1, 1, 0], [-1, 0, 0, 1]])
def CNOTm : M4 := ofRows (re [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
/-- 1 + iX, 1 − iX, 1 + iZ: each is √2 times a one-qubit unitary. -/
def VX : M2 := ofRows2 [[(1, 0), (0, 1)], [(0, 1), (1, 0)]]
def VXi : M2 := ofRows2 [[(1, 0), (0, -1)], [(0, -1), (1, 0)]]
def VZ : M2 := ofRows2 [[(1, 1), (0, 0)], [(0, 0), (1, -1)]]

/-- A circuit skeleton: local gates, and slots that a chosen entangler fills. -/
inductive Slot (n : Nat) where
  | loc (i : Fin n) (m : M2)
  | ent (i j : Fin n) (h : i ≠ j)
def fill (e : Fin n → Fin n → List (Gate n)) : List (Slot n) → List (Gate n)
  | [] => []
  | .loc i m :: S => .one i m :: fill e S
  | .ent i j _ :: S => e i j ++ fill e S
def entCount : List (Slot n) → Nat
  | [] => 0
  | .loc _ _ :: S => entCount S
  | .ent _ _ _ :: S => entCount S + 1
def ybGate (i j : Fin n) : List (Gate n) := [.two i j Rm]
def bareCNOT (i j : Fin n) : List (Gate n) := [.two i j CNOTm]
def dressedCNOT (i j : Fin n) : List (Gate n) := [.one i VXi, .two i j CNOTm, .one i VZ, .one i VX, .one j VX]
def smul (c : G) (ψ : State n) : State n := fun b => gmul c (ψ b)
def gpow (c : G) : Nat → G
  | 0 => (1, 0)
  | k + 1 => gmul c (gpow c k)

theorem run_append (C D : List (Gate n)) (ψ : State n) : run (C ++ D) ψ = run D (run C ψ) := by
  induction C generalizing ψ with
  | nil => rfl
  | cons g C ih => simp only [List.cons_append, run, ih]
theorem app_smul (g : Gate n) (c : G) (ψ : State n) : g.app (smul c ψ) = smul c (g.app ψ) := by
  cases g <;> funext b <;> simp only [Gate.app, ap1, ap2, smul, sB_mul, gmul_left c]
theorem run_smul (C : List (Gate n)) (c : G) (ψ : State n) : run C (smul c ψ) = smul c (run C ψ) := by
  induction C generalizing ψ with
  | nil => rfl
  | cons g C ih => simp only [run, app_smul, ih]

theorem dressed_eq_R {i j : Fin n} (h : i ≠ j) (ψ : State n) :
    run (dressedCNOT i j) ψ = smul (2, 2) (run (ybGate i j) ψ) := by
  funext b
  simp only [dressedCNOT, ybGate, run, Gate.app, ap1, ap2, smul, sB, upd_same, upd_other _ _ h, upd_other _ _ h.symm,
    upd3 _ h, upd3 _ h.symm, upd_upd, upd_comm _ h.symm]
  cases b i <;> cases b j <;>
    simp [VX, VXi, VZ, CNOTm, Rm, ofRows, ofRows2, re, gadd, gmul] <;> constructor <;> omega

/-- WHOLE-CIRCUIT LOCAL EQUIVALENCE. In any circuit on any number of qubits, replacing every
    Yang–Baxter gate by the dressed CNOT changes the final state only by the scalar (2+2i)^k,
    k the number of entangling slots. Slots and local gates stay where they are. -/
theorem circuit_local_equivalence (S : List (Slot n)) (ψ : State n) :
    run (fill dressedCNOT S) ψ = smul (gpow (2, 2) (entCount S)) (run (fill ybGate S) ψ) := by
  induction S generalizing ψ with
  | nil => funext b; simp [fill, run, smul, entCount, gpow, gmul]
  | cons s S ih =>
    cases s with
    | loc i m => simp only [fill, run, ih, entCount]
    | ent i j h =>
      simp only [fill, run_append, dressed_eq_R h, run_smul, ih, entCount]
      funext b; simp only [smul, gpow, gmul_assoc]; rw [gmul_left]

/-! ## Part 4 -/
/-- Integer generator (q,a,b,c); the published angles are (a,b,c)/q with q = 8192. -/
structure Gen where
  (q a b c : Int)
def Gen.den (g : Gen) : Int := g.q * g.q + (g.a * g.a + g.b * g.b + g.c * g.c)
/-- Eq. (cayley_su2) times its denominator. -/
def Gen.mat (g : Gen) : M2 := fun s t =>
  let w := g.q * g.q - (g.a * g.a + g.b * g.b + g.c * g.c)
  match s, t with
  | false, false => (w, -(2 * g.q * g.c))
  | false, true => (-(2 * g.q * g.b), -(2 * g.q * g.a))
  | true, false => (2 * g.q * g.b, -(2 * g.q * g.a))
  | true, true => (w, 2 * g.q * g.c)
theorem Gen.unit (g : Gen) : Unit2 (g.den * g.den) g.mat := by
  intro s t
  cases s <;> cases t <;> simp [sB, Gen.mat, Gen.den, conj, gmul, gadd, int] <;> grind
theorem Rm_unit : Unit4 2 Rm := by unfold Unit4; decide
theorem CNOTm_unit : Unit4 1 CNOTm := by unfold Unit4; decide

/-- Entangler positions of layer l: (q,q+1) with q ≡ l mod 2, plus (n−1,0) in odd layers. -/
def bonds (n l : Nat) : List { p : Fin n × Fin n // p.1 ≠ p.2 } :=
  (List.finRange n).filterMap (fun q =>
    if h : q.1 + 1 < n ∧ q.1 % 2 = l % 2 then some ⟨(q, ⟨q.1 + 1, h.1⟩), by intro e; have := congrArg Fin.val e; simp at this⟩ else none) ++
  (if h : l % 2 = 1 ∧ 2 ≤ n then [⟨(⟨n - 1, by omega⟩, ⟨0, by omega⟩), by intro e; have := congrArg Fin.val e; simp at this; omega⟩] else [])
def layer (n : Nat) (gen : Nat → Nat → Gen) (l : Nat) : List (UGate n) :=
  (List.finRange n).map (fun q => ⟨.one q (gen l q).mat, _, (gen l q).unit⟩) ++
  (bonds n l).map (fun p => ⟨.two p.1.1 p.1.2 Rm, 2, p.2, Rm_unit⟩)
/-- The published brickwork with arbitrary integer generators. -/
def published (n depth : Nat) (gen : Nat → Nat → Gen) : List (UGate n) :=
  (List.range depth).flatMap (layer n gen)

/-- The published circuit family is exactly unitary after clearing denominators, for every
    register size, depth and choice of integer generators. -/
theorem published_unitary (n depth : Nat) (gen : Nat → Nat → Gen) (ψ φ : State n) :
    inner (run ((published n depth gen).map (·.g)) ψ) (run ((published n depth gen).map (·.g)) φ)
      = gmul (int (scale (published n depth gen))) (inner ψ φ) := circuit_unitary _ ψ φ

/-- The 10-qubit bonds are the ones in the published script. -/
theorem bonds_ten : (bonds 10 0).map (fun p => (p.1.1.1, p.1.2.1)) = [(0,1),(2,3),(4,5),(6,7),(8,9)] ∧
    (bonds 10 1).map (fun p => (p.1.1.1, p.1.2.1)) = [(1,2),(3,4),(5,6),(7,8),(9,0)] := by decide

/-! ## Part 5 -/
abbrev L := List (List G)
def dot (u v : List G) : G := (List.zipWith gmul u v).foldl gadd (0, 0)
def mul (A B : L) : L := A.map fun r => (List.range (B.headD []).length).map fun j => dot r (B.map (·.getD j (0, 0)))
def madd (A B : L) : L := List.zipWith (List.zipWith gadd) A B
def sc (c : G) (A : L) : L := A.map (·.map (gmul c))
def kron (A B : L) : L := A.flatMap fun ra => B.map fun rb => ra.flatMap fun a => rb.map (gmul a)
def I2 : L := re [[1, 0], [0, 1]]
inductive P where | X | Y | Z deriving DecidableEq
def P.m : P → L
  | .X => re [[0, 1], [1, 0]]
  | .Y => [[(0, 0), (0, -1)], [(0, 1), (0, 0)]]
  | .Z => re [[1, 0], [0, -1]]
/-- Braid form of the Yang–Baxter equation. -/
def YBE (A : L) : Prop :=
  mul (mul (kron A I2) (kron I2 A)) (kron A I2) = mul (mul (kron I2 A) (kron A I2)) (kron I2 A)
instance (A : L) : Decidable (YBE A) := inferInstanceAs (Decidable (_ = _))
/-- c + s·i P⊗Q, proportional to exp(iθ P⊗Q) with tan θ = s/c. c = s = 1 is θ = π/4. -/
def rot (c s : Int) (p q : P) : L := madd (sc (c, 0) (kron I2 I2)) (sc (0, s) (kron p.m q.m))
def R : L := re [[1, 0, 0, 1], [0, 1, 1, 0], [0, -1, 1, 0], [-1, 0, 0, 1]]
def CNOT : L := re [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]]
def ISWAP : L := [[(1,0),(0,0),(0,0),(0,0)], [(0,0),(0,0),(0,1),(0,0)], [(0,0),(0,1),(0,0),(0,0)], [(0,0),(0,0),(0,0),(1,0)]]

/-- Neighbouring generators P⊗Q⊗1 and 1⊗P⊗Q anticommute. -/
def Anti (A : L) : Prop := mul (kron A I2) (kron I2 A) = sc (-1, 0) (mul (kron I2 A) (kron A I2))
instance (A : L) : Decidable (Anti A) := inferInstanceAs (Decidable (_ = _))

theorem R_eq_rot : R = rot 1 1 .Y .X := by decide
/-- At θ = π/4 a Pauli generator is braid-compatible exactly when P ≠ Q, which is exactly
    when neighbouring generators anticommute. -/
theorem pauli_ybe_iff (p q : P) : YBE (rot 1 1 p q) ↔ p ≠ q := by cases p <;> cases q <;> decide
theorem pauli_anti_iff (p q : P) : Anti (kron p.m q.m) ↔ p ≠ q := by cases p <;> cases q <;> decide

/-- Bare CNOT is braid-incompatible. -/
theorem bare_CNOT_not_ybe : ¬ YBE CNOT := by decide
/-- CNOT is a dressing of the braid-compatible generator Z⊗X:
    ((1 − iZ) ⊗ (1 − iX)) · (1 + i Z⊗X) = (2 − 2i) · CNOT. -/
theorem CNOT_is_dressed_ZX :
    mul (kron (madd I2 (sc (0, -1) P.Z.m)) (madd I2 (sc (0, -1) P.X.m))) (rot 1 1 .Z .X) = sc (2, -2) CNOT := by decide
/-- So local equivalence does not preserve the braid equation: `rot 1 1 Z X` and CNOT differ by
    one-qubit gates only, the first satisfies the equation and the second does not. -/
theorem local_equivalence_not_ybe_preserving :
    YBE (rot 1 1 .Z .X) ∧ ¬ YBE CNOT ∧
    mul (kron (madd I2 (sc (0, -1) P.Z.m)) (madd I2 (sc (0, -1) P.X.m))) (rot 1 1 .Z .X) = sc (2, -2) CNOT :=
  ⟨by decide, bare_CNOT_not_ybe, CNOT_is_dressed_ZX⟩

/-- Anticommuting neighbours without the braid equation: same generator as R, angle tan θ = 1/2. -/
theorem anticommuting_without_ybe : Anti (kron P.Y.m P.X.m) ∧ ¬ YBE (rot 2 1 .Y .X) := by decide
/-- The braid equation without anticommuting neighbours: iSWAP, generator X⊗X + Y⊗Y. -/
theorem ybe_without_anticommuting :
    YBE ISWAP ∧ ¬ Anti (madd (kron P.X.m P.X.m) (kron P.Y.m P.Y.m)) := by decide

end RltBh001b
