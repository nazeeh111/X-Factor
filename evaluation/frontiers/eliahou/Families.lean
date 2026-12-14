import Semigroup

open Finset
open scoped Classical
noncomputable section

namespace Apery
variable {n : ℕ}

namespace Window

variable (s : Window n)

/-- A factor of the first layer with offset g can be used at most three times
to cover reachable residues below 4g. Common factors do not require coprimality. -/
theorem spaced {g : ℕ} (gpos : 0 < g) (glt : g < s.m) (gm : g ∣ s.m)
    (ga : ∀ t, g ∣ s.a t) (i j : Fin n) (step : s.a i = s.m + g)
    (small : ∀ k, k ≠ j → s.a k % s.m ≤ 4 * g) : s.Cover := by
  refine ⟨j, fun k h x lt => ?_⟩
  have div : g ∣ s.mass x := dvd_sum fun t _ => dvd_mul_of_dvd_right (ga t) _
  have d : g ∣ s.mass x % s.m := by
    rw [Nat.dvd_iff_mod_eq_zero, Nat.mod_mod_of_dvd _ gm, Nat.mod_eq_zero_of_dvd div]
  obtain ⟨r,eq⟩ := d
  have b : r < 4 := by
    have u := lt_of_lt_of_le lt (small k h)
    rw [eq, mul_comm g r] at u
    exact Nat.lt_of_mul_lt_mul_right u
  have residue : s.a i % s.m = g := by
    rw [step, Nat.mod_eq_sub_mod (by omega), Nat.add_sub_cancel_left, Nat.mod_eq_of_lt glt]
  have hw : s.mass (Pi.single i r) = r * s.a i := by simp [mass, Pi.single_apply]
  have hr : s.raw (Pi.single i r) = r * g := by
    simpa only [residue] using
      (show s.raw (Pi.single i r) = r * (s.a i % s.m) by simp [raw,Pi.single_apply])
  refine ⟨Pi.single i r,hr.trans ((mul_comm r g).trans eq.symm),?_⟩
  rw [hw,hr,step,mul_add]
  exact Nat.add_le_add_right (Nat.mul_le_mul_right _ (by omega)) _

theorem near_one (i j : Fin n) (hm : 1 < s.m) (step : s.a i = s.m + 1)
    (small : ∀ k, k ≠ j → s.a k % s.m ≤ 4) : s.Cover :=
  s.spaced (g := 1) (by decide) hm (one_dvd _) (fun _ => one_dvd _) i j step
    (by simpa using small)

end Window

/-- Four left primitives m, m+1, m+k, b with k≤4. No upper bound on the conductor. -/
theorem four (s : Window 3) {S : ℕ → Prop} (h : Presentation s S)
    (hm : 1 < s.m) (h0 : s.a 0 = s.m + 1) (h1 : s.a 1 ≤ s.m + 4) :
    s.q * (thresholdSums S s.c s.m).card ≤
      (atoms S s.c).card * (left S s.c).card + s.ρ := by
  apply eliahou s h
  apply s.near_one 0 2 hm h0
  intro k ne
  have lo := (s.generators k).1
  have ub : s.a k ≤ s.m + 4 := by
    rcases (show k = 0 ∨ k = 1 by omega) with e|e
    · rw [e,h0]; omega
    · exact e.symm ▸ h1
  rw [Nat.mod_eq_sub_mod lo.le]
  exact (Nat.mod_le _ _).trans (by omega)

end Apery
