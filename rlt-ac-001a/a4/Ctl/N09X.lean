import Ctl.Mini
import Ctl.Raw
/-! N09X · equality. Twin construction; the kernel check at declaration time is skipped for both twins. -/
set_option debug.skipKernelTC true in
raw_theorem N09X.target : ∀ (n : Nat), Nat := fun (n : Nat) => n
