import Lean
/-! Commands that hand a statement and a proof term to the kernel without elaborator repair:
statement and term are elaborated separately and joined as they stand. -/
open Lean Elab Command Term Meta

/-- Application node built without any type check. -/
elab "app!(" f:term ", " a:term ")" : term => do
  let f ← elabTerm f none
  let a ← elabTerm a none
  synthesizeSyntheticMVarsNoPostponing
  return .app (← instantiateMVars f) (← instantiateMVars a)

def addRaw (isThm : Bool) (n : Name) (ty val : Term) : CommandElabM Unit := liftTermElabM do
  let t ← elabTerm ty none
  synthesizeSyntheticMVarsNoPostponing
  let t ← instantiateMVars t
  let v ← elabTerm val none
  synthesizeSyntheticMVarsNoPostponing
  let v ← instantiateMVars v
  if t.hasMVar || v.hasMVar then throwError "unassigned metavariables in a raw declaration"
  if isThm then
    addDecl (.thmDecl { name := n, levelParams := [], type := t, value := v })
  else
    addDecl (.defnDecl { name := n, levelParams := [], type := t, value := v, hints := .abbrev, safety := .safe })

elab "raw_theorem " n:ident " : " t:term " := " v:term : command => addRaw true n.getId t v
elab "raw_def " n:ident " : " t:term " := " v:term : command => addRaw false n.getId t v
