inductive Tree (ε ρ : Type) : Type
  | ret (v : ρ)
  | tau (t : Tree ε ρ)
  | vis (e : ε) (k : Nat → Tree ε ρ)

namespace Tree
variable {ε α : Type}

/-- Run for at most `n` silent steps. -/
def runFor : Nat → Tree ε α → Option α
  | _, ret v => some v
  | 0, tau _ => none
  | n + 1, tau t => runFor n t
  | _, vis _ _ => none

/-- An answer is stable under more fuel. -/
theorem target (n : Nat) (t : Tree ε α) (v : α) (h : runFor n t = some v) :
    ∀ m, n ≤ m → runFor m t = some v := by
  have stable : ∀ m, n ≤ m → runFor m t = some v := by
    induction t generalizing n with
    | ret w => intro m _; simpa [runFor] using h
    | tau t ih =>
      intro m hm
      cases n with
      | zero => simp [runFor] at h
      | succ n =>
        cases m with
        | zero => exact absurd hm (Nat.not_succ_le_zero _)
        | succ m => simpa [runFor] using ih n (by simpa [runFor] using h) m (Nat.le_of_succ_le_succ hm)
    | vis e k _ => simp [runFor] at h
  exact stable

end Tree

example : ∀ (ε α : Type) (n : Nat) (t : Tree ε α) (v : α), Tree.runFor n t = some v → ∀ m, n ≤ m → Tree.runFor m t = some v := fun _ _ => Tree.target
