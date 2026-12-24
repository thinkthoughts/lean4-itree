inductive Tree (ε ρ : Type) : Type
  | ret (v : ρ)
  | tau (t : Tree ε ρ)
  | vis (e : ε) (k : Nat → Tree ε ρ)

namespace Tree
variable {ε α β γ : Type}

/-- Apply `f` to every returned value; steps and events are kept. -/
def map (f : α → β) : Tree ε α → Tree ε β
  | ret v => ret (f v)
  | tau t => tau (map f t)
  | vis e k => vis e (fun n => map f (k n))

/-- Composition of maps. -/
theorem target (f : α → α) (t : Tree ε α) : map f (map f t) = map (fun x => f (f x)) t := by
  induction t with
  | ret v => rfl
  | tau t ih => simp [map, ih]
  | vis e k ih => simp only [map]; exact congrArg _ (funext ih)

end Tree
