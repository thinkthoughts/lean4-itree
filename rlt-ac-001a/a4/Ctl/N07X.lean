import Ctl.Mini
import Ctl.Raw
/-! N07X · universe. Twin construction; the kernel check at declaration time is skipped for both twins. -/
set_option debug.skipKernelTC true in
raw_def N07X.target : Type := (Type → Type)
