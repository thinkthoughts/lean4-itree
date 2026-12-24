/-- `0 + 1 + ... + n`. -/
def sumTo : Nat → Nat
  | 0 => 0
  | n + 1 => sumTo n + (n + 1)

/-- A small case. -/
theorem target_small : sumTo 10 = 55 := by decide

/-- The registered value. -/
theorem target : sumTo 100 = 5050 := by rfl

#print axioms target
