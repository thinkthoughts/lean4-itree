inductive Tree (ε ρ : Type) : Type
  | ret (v : ρ)
  | tau (t : Tree ε ρ)
  | vis (e : ε) (k : Nat → Tree ε ρ)

namespace Tree
variable {ε α : Type}

/-- `n` silent steps in front of `t`. -/
def tauN : Nat → Tree ε α → Tree ε α
  | 0, t => t
  | n + 1, t => tau (tauN n t)

/-- Run for at most `n` silent steps; `some v` when the tree has returned `v` by then. -/
def runFor : Nat → Tree ε α → Option α
  | 0, _ => none
  | _ + 1, ret v => some v
  | n + 1, tau t => runFor n t
  | _ + 1, vis _ _ => none

/-- `t` is a return of `v` behind at most `n` silent steps. -/
def Within (n : Nat) (t : Tree ε α) (v : α) : Prop :=
  ∃ j, j < n ∧ t = tauN j (ret v)

/-- The runner agrees with its specification. -/
theorem target (n : Nat) (t : Tree ε α) (v : α) : runFor n t = some v ↔ Within n t v := by
  constructor
  · induction t generalizing n with
    | ret w =>
      cases n with
      | zero => intro h; simp [runFor] at h
      | succ n => intro h; simp only [runFor] at h; cases h; exact ⟨0, Nat.succ_pos _, rfl⟩
    | tau t ih =>
      cases n with
      | zero => intro h; simp [runFor] at h
      | succ n =>
        intro h
        obtain ⟨j, hj, e⟩ := ih n (by simpa [runFor] using h)
        exact ⟨j + 1, Nat.succ_lt_succ hj, by rw [e]; rfl⟩
    | vis e k _ => cases n <;> intro h <;> simp [runFor] at h
  · rintro ⟨j, hj, rfl⟩
    induction j generalizing n with
    | zero => cases n with
      | zero => exact absurd hj (Nat.lt_irrefl _)
      | succ n => simp [tauN, runFor]
    | succ j ih =>
      cases n with
      | zero => exact absurd hj (Nat.not_lt_zero _)
      | succ n => simpa [tauN, runFor] using ih n (Nat.lt_of_succ_lt_succ hj)

end Tree

example : Tree.runFor 0 (.ret 5 : Tree Nat Nat) = none ∧ Tree.runFor 2 (.tau (.tau (.ret 5)) : Tree Nat Nat) = none := by decide
