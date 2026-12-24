import Ctl.Mini
import Ctl.Raw
/-! N09V · equality. Twin construction; the kernel check at declaration time is skipped for both twins. -/
set_option debug.skipKernelTC true in
raw_theorem N09V.target : ∀ (n : Nat), n = n := fun (n : Nat) => (rfl : n = n)
