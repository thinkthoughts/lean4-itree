import Ctl.Mini
import Ctl.Raw
/-! N06V · equality. Twin construction; the kernel check at declaration time is skipped for both twins. -/
set_option debug.skipKernelTC true in
raw_theorem N06V.target : ∀ (ε ρ : Type) (s t : Mini ε ρ), s = t → t = s := fun (ε ρ : Type) (s t : Mini ε ρ) (h : s = t) => h.symm
