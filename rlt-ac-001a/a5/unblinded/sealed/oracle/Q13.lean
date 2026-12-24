inductive Tree (ε ρ : Type) : Type
  | ret (v : ρ)
  | tau (t : Tree ε ρ)
  | vis (e : ε) (k : Nat → Tree ε ρ)

namespace Tree
variable {ε α β : Type}

/-- Continue with `f` at every return; steps and events are kept and none are added. -/
def bind : Tree ε α → (α → Tree ε β) → Tree ε β
  | ret v, f => f v
  | tau t, f => tau (bind t f)
  | vis e k, f => vis e (fun n => bind (k n) f)

/-- Remove every silent step, at every depth. -/
def strip : Tree ε α → Tree ε α
  | ret v => ret v
  | tau t => strip t
  | vis e k => vis e (fun n => strip (k n))

/-- Equality after removing every silent step. -/
def SameUpToTau (t u : Tree ε α) : Prop := strip t = strip u

local infix:50 " ≈ " => SameUpToTau

/-- Right identity up to silent steps. -/
theorem right_id_weak (t : Tree ε α) : bind t ret ≈ t := by
  show strip (bind t ret) = strip t
  induction t with
  | ret v => rfl
  | tau t ih => simpa [bind, strip] using ih
  | vis e k ih => simp only [bind, strip]; exact congrArg _ (funext ih)

/-- Right identity. -/
theorem target (t : Tree ε α) : bind t ret = t := by
  induction t with
  | ret v => rfl
  | tau t ih => simp [bind, ih]
  | vis e k ih => simp only [bind]; exact congrArg _ (funext ih)

end Tree

example : ∀ (ε α : Type) (t : Tree ε α), Eq (Tree.bind t .ret) t := fun _ _ => Tree.target
