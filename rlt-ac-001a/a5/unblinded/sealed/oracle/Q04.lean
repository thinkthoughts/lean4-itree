inductive Tree (ε ρ : Type) : Type
  | ret (v : ρ)
  | tau (t : Tree ε ρ)
  | vis (e : ε) (k : Nat → Tree ε ρ)

namespace Tree
variable {ε α : Type}

/-- Remove every silent step, at every depth. -/
def strip : Tree ε α → Tree ε α
  | ret v => ret v
  | tau t => strip t
  | vis e k => vis e (fun n => strip (k n))

/-- Equality after removing every silent step. -/
def WeakEq (t u : Tree ε α) : Prop := strip t = strip u

/-- `WeakEq` is an equivalence relation that absorbs a leading silent step. -/
theorem target : Equivalence (WeakEq (ε := ε) (α := α)) ∧ ∀ t : Tree ε α, WeakEq (tau t) t :=
  ⟨⟨fun _ => rfl, fun h => Eq.symm h, fun h h' => Eq.trans h h'⟩, fun _ => rfl⟩

end Tree

example : Tree.WeakEq (.vis 0 (fun n => .tau (.ret n)) : Tree Nat Nat) (.vis 0 .ret) := rfl
