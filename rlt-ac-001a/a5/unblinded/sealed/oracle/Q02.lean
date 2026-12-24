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

/-- Number of silent steps before the first return or event. -/
def countTau : Tree ε α → Nat
  | tau t => countTau t + 1
  | _ => 0

/-- Effect of `tauN` on the number of leading silent steps. -/
theorem target (n : Nat) (t : Tree ε α) : countTau (tauN n t) ≥ countTau t + n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih => simp only [tauN, countTau]; omega

end Tree

example : ∃ g : Nat → Nat → Nat, (∀ n c, g n c ≥ c + n) ∧ ¬ ∀ n c, g n c = c + n := ⟨fun n c => c + n + 1, fun n c => Nat.le_succ (c + n), fun h => absurd (h 0 0) (by decide)⟩
