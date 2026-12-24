import Ctl.Mini
import Ctl.Raw
raw_theorem N06V.target : ∀ (ε ρ : Type) (s t : Mini ε ρ), s = t → t = s := fun (ε ρ : Type) (s t : Mini ε ρ) (h : s = t) => h.symm
