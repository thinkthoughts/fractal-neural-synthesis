/- Reads a lean4export NDJSON file back and compares every constant's type (and value) with the
   environment Lean itself loaded, up to bound-variable names (the exporter shares subterms that
   differ only in those). It shares no code with the exporter.
   lean --run RoundTrip.lean MODULE FILE -/
import Lean
import Std.Data.HashMap
open Lean
/-- Removes metadata. Memoised, so shared subterms stay shared. -/
partial def stripM (e : Expr) : StateM (Std.HashMap Expr Expr) Expr := do
  if let some r := (← get)[e]? then return r
  let r ← match e with
    | .mdata _ e' => stripM e'
    | .app f a => pure (.app (← stripM f) (← stripM a))
    | .lam n t b i => pure (.lam n (← stripM t) (← stripM b) i)
    | .forallE n t b i => pure (.forallE n (← stripM t) (← stripM b) i)
    | .letE n t v b d => pure (.letE n (← stripM t) (← stripM v) (← stripM b) d)
    | .proj s i e' => pure (.proj s i (← stripM e'))
    | e => pure e
  keep e r
where keep (e r : Expr) : StateM (Std.HashMap Expr Expr) Expr := do modify (·.insert e r); return r
def strip (e : Expr) : Expr := (stripM e |>.run {}).1
def main (args : List String) : IO UInt32 := do
  initSearchPath (← findSysroot)
  let [mod, file] := args | return 2
  let env ← importModules #[{ module := mod.toName }] {}
  let mut ns : Array Name := #[.anonymous]
  let mut ls : Array Level := #[.zero]
  let mut es : Array Expr := #[]
  let mut n := 0; let mut bad := 0; let mut axs := #[]
  let nat (j : Json) (k : String) : IO Nat := IO.ofExcept (do (← j.getObjVal? k).getNat?)
  let arr (j : Json) (k : String) : IO (Array Nat) := IO.ofExcept (do (← (← j.getObjVal? k).getArr?).mapM (·.getNat?))
  for line in (← IO.FS.lines file) do
    let j ← IO.ofExcept (Json.parse line)
    let get := fun k => (j.getObjVal? k).toOption
    if let some _ := get "in" then
      if let some v := get "str" then ns := ns.push (.str ns[← nat v "pre"]! (← IO.ofExcept (v.getObjValAs? String "str")))
      else if let some v := get "num" then ns := ns.push (.num ns[← nat v "pre"]! (← nat v "i"))
    else if let some _ := get "il" then
      if let some v := get "succ" then ls := ls.push (.succ ls[← IO.ofExcept v.getNat?]!)
      else if let some v := get "param" then ls := ls.push (.param ns[← IO.ofExcept v.getNat?]!)
      else
        let two := fun (v : Json) => IO.ofExcept (do (← v.getArr?).mapM (·.getNat?))
        if let some v := get "max" then let p ← two v; ls := ls.push (.max ls[p[0]!]! ls[p[1]!]!)
        else if let some v := get "imax" then let p ← two v; ls := ls.push (.imax ls[p[0]!]! ls[p[1]!]!)
    else if let some _ := get "ie" then
      let bi := fun (v : Json) => match v.getObjValAs? String "binderInfo" with
        | .ok "implicit" => BinderInfo.implicit | .ok "strictImplicit" => .strictImplicit | .ok "instImplicit" => .instImplicit | _ => .default
      let e : Expr ←
        if let some v := get "bvar" then pure (.bvar (← IO.ofExcept v.getNat?))
        else if let some v := get "sort" then pure (.sort ls[← IO.ofExcept v.getNat?]!)
        else if let some v := get "const" then pure (.const ns[← nat v "name"]! ((← arr v "us").map (ls[·]!)).toList)
        else if let some v := get "app" then pure (.app es[← nat v "fn"]! es[← nat v "arg"]!)
        else if let some v := get "lam" then pure (.lam ns[← nat v "name"]! es[← nat v "type"]! es[← nat v "body"]! (bi v))
        else if let some v := get "forallE" then pure (.forallE ns[← nat v "name"]! es[← nat v "type"]! es[← nat v "body"]! (bi v))
        else if let some v := get "letE" then pure (.letE ns[← nat v "name"]! es[← nat v "type"]! es[← nat v "value"]! es[← nat v "body"]! ((v.getObjValAs? Bool "nondep").toOption.getD false))
        else if let some v := get "proj" then pure (.proj ns[← nat v "typeName"]! (← nat v "idx") es[← nat v "struct"]!)
        else if let some v := get "natVal" then pure (.lit (.natVal ((← IO.ofExcept v.getStr?).toNat!)))
        else if let some v := get "strVal" then pure (.lit (.strVal (← IO.ofExcept v.getStr?)))
        else throw (IO.userError s!"unknown expression {line}")
      es := es.push e
    else
      let check := fun (v : Json) => do
        let c := ns[← nat v "name"]!
        let some ci := env.find? c | return false
        let mut ok := (strip ci.type) == es[← nat v "type"]!
        if (v.getObjVal? "value").toOption.isSome then
          let some val := ci.value? (allowOpaque := true) | return false
          ok := ok && (strip val) == es[← nat v "value"]!
        return ok
      let mut items : Array Json := #[]
      for k in ["def", "thm", "opaque", "axiom", "quot"] do
        if let some v := get k then
          items := items.push v
          if k == "axiom" then axs := axs.push ns[← nat v "name"]!
      if let some v := get "inductive" then
        for k in ["types", "ctors", "recs"] do
          if let some (.arr a) := (v.getObjVal? k).toOption then items := items ++ a
      for v in items do
        n := n + 1
        unless (← check v) do bad := bad + 1; if bad < 6 then IO.println s!"MISMATCH {ns[← nat v "name"]!}"
  IO.println s!"compared {n} constants, {bad} mismatches, axioms {axs}"
  return if bad == 0 && n > 0 then 0 else 1
