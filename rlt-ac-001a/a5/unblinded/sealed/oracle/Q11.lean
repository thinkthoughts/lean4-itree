inductive Tree (ε ρ : Type) : Type
  | ret (v : ρ)
  | tau (t : Tree ε ρ)
  | vis (e : ε) (k : Nat → Tree ε ρ)

namespace Tree
variable {ε α β : Type}

/-- Apply `f` to every returned value; steps and events are kept. -/
def map (f : α → β) : Tree ε α → Tree ε β
  | ret v => ret (f v)
  | tau t => tau (map f t)
  | vis e k => vis e (fun n => map f (k n))

/-- Mapping the identity changes nothing. -/
theorem target (t : Tree ε α) : map id t = t := by
  induction t with
  | ret v => exact congrArg ret rfl
  | tau t ih => simp [map, ih]
  | vis e k ih => simp only [map]; exact congrArg _ (funext ih)

end Tree

example : ∀ (ε α : Type) (t : Tree ε α), Tree.map id t = t := fun _ _ t => Tree.target t
