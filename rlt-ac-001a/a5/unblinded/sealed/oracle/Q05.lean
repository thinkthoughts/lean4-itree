inductive Tree (ε ρ : Type) : Type
  | ret (v : ρ)
  | tau (t : Tree ε ρ)
  | vis (e : ε) (k : Nat → Tree ε ρ)

namespace Tree
variable {ε α : Type}

/-- Structural bisimilarity: equal returns, matching silent steps, the same event with related continuations. -/
inductive Bisim : Tree ε α → Tree ε α → Prop
  | ret (v : α) : Bisim (ret v) (ret v)
  | tau {t u} : Bisim t u → Bisim (tau t) (tau u)
  | vis (e e' : ε) {k l} : (∀ n, Bisim (k n) (l n)) → Bisim (vis e k) (vis e' l)

/-- Bisimilarity is equality. -/
theorem target (t u : Tree Unit α) : Bisim t u ↔ t = u := by
  constructor
  · intro h
    induction h with
    | ret v => rfl
    | tau _ ih => exact congrArg _ ih
    | vis e _ _ ih => exact congrArg _ (funext ih)
  · intro h; subst h
    induction t with
    | ret v => exact .ret v
    | tau t ih => exact .tau ih
    | vis e k ih => exact .vis e e ih

end Tree

example : ∃ t u : Tree Nat Nat, Tree.Bisim t u ∧ t ≠ u :=
  ⟨.vis 0 .ret, .vis 1 .ret, .vis 0 1 (fun n => .ret n), fun h => by injection h; contradiction⟩
