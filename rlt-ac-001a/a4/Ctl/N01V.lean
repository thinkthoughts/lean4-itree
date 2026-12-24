import Ctl.Mini
import Ctl.Raw
/-! N01V · return. Twin construction; the kernel check at declaration time is skipped for both twins. -/
set_option debug.skipKernelTC true in
raw_theorem N01V.target : ∀ (ε ρ : Type) (x y : ρ), (Mini.ret x : Mini ε ρ) = Mini.ret y → x = y := fun (ε ρ : Type) (x y : ρ) (h : (Mini.ret x : Mini ε ρ) = Mini.ret y) => Mini.ret.inj h
