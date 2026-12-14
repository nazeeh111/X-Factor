import Counts

open Finset
open scoped Classical
noncomputable section

namespace Apery
variable {n : ℕ}

namespace Window

variable (s : Window n)

def axis (x : V n) (i : Fin n) : ℕ := x i * s.a i / s.m

theorem not_small {x : V n} (pos : 0 < s.mass x) : s.m ≤ s.mass x := by
  by_contra! h
  have z : ∀ i, x i = 0 := by
    intro i
    by_contra! ne
    have b := Nat.mul_le_mul_right (s.a i) (show 1 ≤ x i by omega)
    rw [one_mul] at b
    have := (s.generators i).1
    have := s.coord x i
    omega
  simp [mass, z] at pos

theorem no_carry {i : Fin n}
    (he : ∀ x : V n, s.mass x % s.m < s.a i % s.m →
      ∃ y : V n, s.raw y = s.mass x % s.m ∧ s.mass y ≤ 3 * s.m + s.raw y)
    {x y : V n} (hx : s.normal x)
    (hw : s.mass x = s.mass y + s.a i)
    (hr : s.raw x = s.raw y + s.a i % s.m) :
    s.mass y % s.m + s.a i % s.m < s.m := by
  by_contra! h
  have a := Nat.mod_lt (s.mass y) s.pos
  have b := Nat.mod_lt (s.a i) s.pos
  have modx : s.mass x % s.m = s.mass y % s.m + s.a i % s.m - s.m := by
    rw [hw, Nat.add_mod, Nat.mod_eq_sub_mod h, Nat.mod_eq_of_lt (by omega)]
  obtain ⟨v, hv, vs⟩ := he x (by omega)
  have vsmod : s.mass x % s.m = s.mass v % s.m := by
    rw [s.raw_mod v, hv, Nat.mod_mod]
  have hvy : s.mass y % s.m ≤ s.raw y := by rw [s.raw_mod]; exact Nat.mod_le _ _
  have ypos := Nat.mod_le (s.mass y) s.m
  have ym := s.not_small (x := y) (by omega)
  have low : ∀ k : ℕ, s.m ≤ k → s.m + k % s.m ≤ k := by
    intro k hk
    have lo := (Nat.le_div_iff_mul_le s.pos).mpr (show 1 * s.m ≤ k by simpa using hk)
    have hh := Nat.mul_le_mul_right s.m lo
    rw [one_mul] at hh
    have := Nat.div_add_mod' k s.m
    omega
  have ylow := low _ ym
  have alow := low _ (s.generators i).1.le
  rcases (s.priority_iff _ _).mp (hx v vsmod) with h | ⟨_,h|⟨h,_⟩⟩ <;> omega

theorem separate (cov : s.Cover) (x : V n) (hx : s.normal x) :
    s.mass x / s.m ≤ ∑ i, s.axis x i := by
  obtain ⟨j,hj⟩ := cov
  induction h : s.mass x using Nat.strong_induction_on generalizing x with
  | ind d ih =>
    by_cases base : ∀ i, i ≠ j → x i = 0
    · have eq : s.mass x = x j * s.a j := by
        unfold mass
        apply sum_eq_single j
        · intro i _ ne
          simp [base i ne]
        · simp
      rw [← h, eq]
      exact single_le_sum (f := s.axis x) (fun _ _ => Nat.zero_le _) (mem_univ j)
    push Not at base
    obtain ⟨i, ne, pos⟩ := base
    let y := Function.update x i (x i - 1)
    have decomp : x = y + Pi.single i 1 := by
      funext k
      by_cases e : k = i
      · subst k
        simp [y, Nat.sub_add_cancel (Nat.one_le_iff_ne_zero.mpr pos)]
      · simp [y, e]
    have le : y ≤ x := by
      intro k
      by_cases e : k = i <;> simp [y,e]
    have hw : s.mass x = s.mass y + s.a i := by
      conv => lhs; rw [decomp, mass_add]
      simp [mass, Pi.single_apply]
    have hr : s.raw x = s.raw y + s.a i % s.m := by
      conv => lhs; rw [decomp, raw_add]
      simp [raw, Pi.single_apply]
    have smaller : s.mass y < d := by have := (s.generators i).1; omega
    have hyp := ih _ smaller y (s.down hx le) rfl
    rw [← h, hw, Nat.add_div_eq_of_add_mod_lt (s.no_carry (hj i ne) hx hw hr)]
    refine le_trans (Nat.add_le_add_right hyp _) ?_
    calc
      _ = ∑ k, (s.axis y k + if k = i then s.a i / s.m else 0) := by
        simp [sum_add_distrib]
      _ ≤ _ := by
        apply sum_le_sum
        intro k _
        by_cases e : k = i
        · subst k
          have t : x i = y i + 1 := by simp [y]; omega
          simp only [axis, ite_true, t, Nat.succ_mul]
          exact Nat.div_add_div_le_add_div
        · simp [e,axis,y]

theorem aggregate (cov : s.Cover) :
    ∑ x ∈ s.A, s.level x ≤ (∑ x ∈ s.A, ∑ i, s.axis x i) + s.ρ := by
  let P := fun x => s.m ≤ s.mass x % s.m + s.ρ
  have h : (s.A.filter P).card ≤ s.ρ := by
    have b : (s.A.filter P).card ≤ (Ico (s.m - s.ρ) s.m).card := by
      apply card_le_card_of_injOn (fun x => s.mass x % s.m)
      · intro x hx
        have h := (mem_filter.mp hx).2
        unfold P at h
        change s.mass x % s.m ∈ Ico (s.m - s.ρ) s.m
        exact mem_Ico.mpr ⟨Nat.sub_le_iff_le_add.mpr h, Nat.mod_lt _ s.pos⟩
      · intro x hx y hy e
        exact s.unique (mem_filter.mp hx).1 (mem_filter.mp hy).1 e
    rw [Nat.card_Ico] at b
    omega
  calc
    _ ≤ ∑ x ∈ s.A, ((∑ i, s.axis x i) + if P x then 1 else 0) := by
      apply sum_le_sum
      intro x hx
      unfold level
      rw [Nat.add_div s.pos, Nat.div_eq_of_lt s.pad, Nat.mod_eq_of_lt s.pad, add_zero]
      exact Nat.add_le_add_right (s.separate cov _ (s.mem.mp hx).2) _
    _ ≤ _ := by simpa [sum_add_distrib,sum_boole] using h

end Window
end Apery
