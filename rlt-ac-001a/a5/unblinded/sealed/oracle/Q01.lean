inductive Tree (ε ρ : Type) : Type
  | ret (v : ρ)
  | tau (t : Tree ε ρ)
  | vis (e : ε) (k : Nat → Tree ε ρ)

namespace Tree
variable {ε α : Type}

/-- Pairwise distinctness of the constructors. -/
theorem target :
    (∀ (v : α) (t : Tree ε α), ret v ≠ tau t) ∧
    (∀ (v : α) (e : ε) (k : Nat → Tree ε α), ret v ≠ vis e k) ∧
    (∀ (t : Tree ε α) (e : ε) (k : Nat → Tree ε α), tau t ≠ vis e k) := by
  refine ⟨?_, ?_, ?_⟩ <;> intros <;> intro h <;> cases h

end Tree

example (ε α : Type) (t : Tree ε α) (e : ε) (k : Nat → Tree ε α) : Tree.tau t ≠ Tree.vis e k := Tree.target.2.2 t e k
