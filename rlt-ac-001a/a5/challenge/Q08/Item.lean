/-- `Diverges step s`: from `s` the machine can step forever. This is the largest predicate for which
every state satisfying it steps to a state satisfying it. -/
def Diverges {σ : Type} (step : σ → Option σ) (s : σ) : Prop :=
  ∃ s', step s = some s' ∧ Diverges step s'
  coinductive_fixpoint

/-- Unfolding equation, and halted states are excluded. -/
theorem target {σ : Type} (step : σ → Option σ) :
    (∀ s, Diverges step s ↔ ∃ s', step s = some s' ∧ Diverges step s') ∧
    (∀ s, step s = none → ¬ Diverges step s) := by
  have unfold_eq : ∀ s, Diverges step s ↔ ∃ s', step s = some s' ∧ Diverges step s' := by
    intro s
    constructor
    · intro h; rw [Diverges] at h; exact h
    · intro h; rw [Diverges]; exact h
  refine ⟨unfold_eq, fun s hs hd => ?_⟩
  obtain ⟨s', h', _⟩ := (unfold_eq s).mp hd
  rw [hs] at h'; cases h'
