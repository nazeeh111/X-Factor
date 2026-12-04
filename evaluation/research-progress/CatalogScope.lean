import Std

-- The bound is proved on Nat before reducing the remaining instances to Fin 4.
theorem small_of_cube_le {n : Nat} (h : n ^ 3 ≤ 42) : n < 4 := by
  by_cases hn : n < 4
  · exact hn
  · have lo : 4 ≤ n := by omega
    have hc : (4 : Nat) ^ 3 ≤ n ^ 3 := Nat.pow_le_pow_left lo 3
    omega

theorem no_nonnegative_cubes_42 (a b c : Nat) : a ^ 3 + b ^ 3 + c ^ 3 ≠ 42 := by
  intro h
  have ha : a < 4 := small_of_cube_le (by omega)
  have hb : b < 4 := small_of_cube_le (by omega)
  have hc : c < 4 := small_of_cube_le (by omega)
  have all : ∀ x y z : Fin 4, x.val ^ 3 + y.val ^ 3 + z.val ^ 3 ≠ 42 := by decide
  exact all ⟨a, ha⟩ ⟨b, hb⟩ ⟨c, hc⟩ h

#print axioms no_nonnegative_cubes_42
