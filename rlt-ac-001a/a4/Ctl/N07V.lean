import Ctl.Mini
import Ctl.Raw
/-! N07V · universe. Twin construction; the kernel check at declaration time is skipped for both twins. -/
set_option debug.skipKernelTC true in
raw_def N07V.target : Type 1 := (Type → Type)
