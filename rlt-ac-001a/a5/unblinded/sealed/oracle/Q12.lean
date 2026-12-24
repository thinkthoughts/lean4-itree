/-- Monotone predicate transformers. -/
def Mono {σ : Type} (f : (σ → Prop) → σ → Prop) : Prop :=
  ∀ p q : σ → Prop, (∀ x, p x → q x) → ∀ x, f p x → f q x

/-- Parameterised greatest fixed point: `x` lies in some `P` with `P ⊆ f (r ∪ P)`. -/
def G {σ : Type} (f : (σ → Prop) → σ → Prop) (r : σ → Prop) (x : σ) : Prop :=
  ∃ P : σ → Prop, (∀ y, P y → f (fun z => r z ∨ P z) y) ∧ P x

/-- Accumulation. -/
theorem target {σ : Type} (f : (σ → Prop) → σ → Prop) (hm : Mono f) (r l : σ → Prop)
    (h : ∀ x, l x → G f (fun z => r z ∨ (l z ∧ r z)) x) : ∀ x, l x → G f r x := by
  intro x hx
  obtain ⟨Q, hQ, hq⟩ := h x hx
  refine ⟨Q, fun y hy => hm _ _ ?_ y (hQ y hy), hq⟩
  rintro z ((hr | hl) | hq)
  · exact Or.inl hr
  · exact Or.inl hl.2
  · exact Or.inr hq

example {σ : Type} (f : (σ → Prop) → σ → Prop) (r l : σ → Prop) : (∀ x, l x → G f (fun z => r z ∨ (l z ∧ r z)) x) ↔ (∀ x, l x → G f r x) := by
  have : (fun z => r z ∨ (l z ∧ r z)) = r := funext fun z => propext ⟨fun h => h.elim id And.right, Or.inl⟩
  rw [this]
