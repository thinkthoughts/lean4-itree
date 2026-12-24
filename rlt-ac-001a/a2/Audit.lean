import ITree
import Paco
/-! RLT-AC-001A stage A2: enumerate the project-owned constants of the elaborated environment.
One JSON object per constant on stdout. Nothing is added to the audited project. -/
open Lean Meta

def ownModules : List Name := [`ITree, `ITree.Basic, `ITree.EffectAlgebra, `ITree.Monad, `ITree.Utils, `Paco, `Paco.Paco, `Paco.PacoDefs]

def kindOf : ConstantInfo → String
  | .axiomInfo _ => "axiom" | .defnInfo _ => "def" | .thmInfo _ => "theorem" | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quot" | .inductInfo _ => "inductive" | .ctorInfo _ => "constructor" | .recInfo _ => "recursor"

/-- Constants in the logical closure, following types and values. -/
partial def closure (env : Environment) (todo : List Name) (seen : NameSet := {}) : NameSet :=
  match todo with
  | [] => seen
  | n :: rest =>
    if seen.contains n then closure env rest seen else
    let seen := seen.insert n
    match env.find? n with
    | none => closure env rest seen
    | some c =>
      let extra := match c with
        | .inductInfo v => v.ctors | .ctorInfo v => [v.induct] | .recInfo v => v.all | _ => []
      closure env (c.getUsedConstantsAsSet.toList ++ extra ++ rest) seen

run_meta do
  let env ← getEnv
  let some audited := (ownModules.mapM fun m => env.getModuleIdx? m) | throwError "an audited module is missing"
  let mut rows : Array Json := #[]
  for (n, c) in env.constants.toList do
    let some idx := env.getModuleIdxFor? n | continue
    unless audited.contains idx do continue
    let axs := (← collectAxioms n).qsort Name.lt
    let cl := closure env [n]
    let meta_ := cl.toList.any fun m => m == ``Lean.Expr || m == ``Lean.Syntax || m == ``Lean.ParserDescr
    let rng ← findDeclarationRanges? n
    let ty ← try (·.pretty 1000000) <$> ppExpr c.type catch _ => pure "<unprintable>"
    let isP ← try isProp c.type catch _ => pure false
    rows := rows.push <| Json.mkObj [
      ("name", toString n), ("module", toString env.header.moduleNames[idx.toNat]!), ("kind", kindOf c),
      ("private", isPrivateName n), ("internal", n.isInternalDetail), ("unsafe", c.isUnsafe), ("partial", c.isPartial),
      ("instance", ← isInstance n), ("proposition", isP), ("metaprogram", meta_),
      ("line", match rng with | some r => toJson r.range.pos.line | none => Json.null),
      ("body", match c with | .axiomInfo _ => "absent" | .inductInfo _ | .ctorInfo _ | .recInfo _ | .quotInfo _ => "primitive" | _ => "present"),
      ("sorryAx", axs.contains ``sorryAx), ("axioms", toJson (axs.map toString)),
      ("usesQPF", cl.toList.any fun m => (`QPF).isPrefixOf m),
      ("closure", cl.size), ("type", ty)]
  for r in rows.qsort (fun a b => a.compress < b.compress) do IO.println r.compress
