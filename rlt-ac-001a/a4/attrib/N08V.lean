import Ctl.Mini
import Ctl.Raw
raw_def N08V.target : ∀ (ε α β : Type) (f : α → β) (t : Mini ε α), Mini ε β := fun (ε α β : Type) (f : α → β) (t : Mini ε α) => Mini.map f t
