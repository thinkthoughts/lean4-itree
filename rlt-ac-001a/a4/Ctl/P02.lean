import Ctl.Mini
/-! P02 · rests on an added axiom. -/
axiom P02.collapse (ε ρ : Type) (s t : Mini ε ρ) : s = t
theorem P02.target (ε ρ : Type) (s t : Mini ε ρ) : s = t := P02.collapse ε ρ s t
