inductive Tree (ε ρ : Type) : Type
  | ret (v : ρ)
  | tau (t : Tree ε ρ)
  | vis (e : ε) (k : Nat → Tree ε ρ)

namespace Tree
variable {ε α β γ : Type}

/-- Continue with `f` at every return; steps and events are kept and none are added. -/
def bind : Tree ε α → (α → Tree ε β) → Tree ε β
  | ret v, f => f v
  | tau t, f => tau (bind t f)
  | vis e k, f => vis e (fun n => bind (k n) f)

/-- Associativity of sequencing. -/
theorem target (t : Tree ε α) (f : α → Tree ε β) (g : β → Tree ε β) :
    bind (bind t f) g = bind t (fun x => bind (f x) g) := by
  induction t with
  | ret v => rfl
  | tau t ih => simp [bind, ih]
  | vis e k ih => simp only [bind]; exact congrArg _ (funext ih)

end Tree
