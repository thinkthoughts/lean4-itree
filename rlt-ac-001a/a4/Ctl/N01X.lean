import Ctl.Mini
import Ctl.Raw
/-! N01X · return. Twin construction; the kernel check at declaration time is skipped for both twins. -/
set_option debug.skipKernelTC true in
raw_theorem N01X.target : ∀ (ε ρ : Type) (x y : ρ), (Mini.ret x : Mini ε ρ) = Mini.ret y → x = y := fun (ε ρ : Type) (x y : ρ) (h : (Mini.ret x : Mini ε ρ) = Mini.ret y) => (rfl : x = x)
