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
theorem target (f : α → β) (g : β → γ) (t : Tree ε α) : map g (map f t) = map (fun x => g (f x)) t := by
  induction t with
  | ret v => rfl
  | tau t ih => simp [map, ih]
  | vis e k ih => simp only [map]; exact congrArg _ (funext ih)

end Tree

example : ∀ (ε α β γ : Type) (f : α → β) (g : β → γ) (t : Tree ε α), Tree.map g (Tree.map f t) = Tree.map (fun x => g (f x)) t := fun _ _ _ _ => Tree.target
