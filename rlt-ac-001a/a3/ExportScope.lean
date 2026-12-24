import Export
/-! Export every constant of one audited scope through the pinned lean4export library. Constants are chosen by
the printed names in SCOPE.json, so private and macro-scoped names are exported exactly as the environment holds them. -/
open Lean
def main (args : List String) : IO Unit := do
  let [scope] := args | throw <| IO.userError "usage: SCOPE.json"
  let .ok (.arr js) := Json.parse (← IO.FS.readFile scope) | throw <| IO.userError "scope"
  let want : Std.HashSet String := js.foldl (fun s j => s.insert (j.getStr?.toOption.getD "")) {}
  initSearchPath (← findSysroot)
  let env ← importModules #[{module := `ITree}, {module := `Paco}] {}
  let own := [`ITree, `ITree.Basic, `ITree.EffectAlgebra, `ITree.Monad, `ITree.Utils, `Paco, `Paco.Paco, `Paco.PacoDefs].filterMap env.getModuleIdx?
  let mut cs := #[]
  for (n, _) in env.constants.toList do
    if let some i := env.getModuleIdxFor? n then
      if own.contains i && want.contains (toString n) then cs := cs.push n
  IO.eprintln s!"selected {cs.size} of {want.size}"
  unless cs.size == want.size do throw <| IO.userError "scope mismatch"
  M.run env do
    let _ ← initState env []
    dumpMetadata
    for c in cs.qsort Name.lt do
      modify (fun st => { st with noMDataExprs := {} })
      dumpConstant c
