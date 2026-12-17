import Representatives

open Finset
open scoped Classical
noncomputable section

namespace Apery
variable {n : ℕ}

namespace Window

variable (s : Window n)

def level (x : V n) : ℕ := (s.mass x + s.ρ) / s.m

def lifts (x : V n) : ℕ := s.q - s.level x

theorem threshold (x : V n) (t : ℕ) :
    s.mass x + t * s.m < s.c ↔ s.level x + t < s.q := by
  unfold level
  rw [← Nat.add_mul_div_right _ _ s.pos, Nat.div_lt_iff_lt_mul s.pos, ← s.depth]
  omega

theorem next_threshold (x : V n) (t : ℕ) :
    s.mass x + t * s.m < s.c + s.m ↔ s.level x + t < s.q + 1 := by
  unfold level
  rw [← Nat.add_mul_div_right _ _ s.pos, Nat.div_lt_iff_lt_mul s.pos, Nat.succ_mul, ← s.depth]
  omega

theorem level_le {x : V n} (hx : x ∈ s.A) : s.level x ≤ s.q := by
  have h := (s.mem.mp hx).1
  have := (s.next_threshold x 0).mp (by simpa using h)
  omega

theorem transfer {b : ℕ} (hb : s.made b) (hi : b < s.c + s.m) :
    ∃ x ∈ s.A, ∃ t : ℕ, b = s.mass x + t * s.m := by
  obtain ⟨y,u,rfl⟩ := hb
  obtain ⟨x,hx,eq,le⟩ := s.select y (by omega)
  refine ⟨x,hx,s.mass y / s.m - s.mass x / s.m + u, ?_⟩
  rw [add_mul, Nat.sub_mul]
  have h1 := Nat.div_add_mod' (s.mass x) s.m
  have h2 := Nat.div_add_mod' (s.mass y) s.m
  omega

theorem same {x y : V n} {i j : ℕ} (hx : x ∈ s.A) (hy : y ∈ s.A)
    (he : s.mass x + i * s.m = s.mass y + j * s.m) : x = y ∧ i = j := by
  have h := congrArg (· % s.m) he
  simp only [Nat.add_mul_mod_self_right] at h
  obtain rfl := s.unique hx hy h
  exact ⟨rfl, Nat.eq_of_mul_eq_mul_right s.pos (Nat.add_left_cancel he)⟩

theorem countL : (∑ x ∈ s.A, s.lifts x) = s.L := by
  let Z : Finset (Σ _ : V n, ℕ) := s.A.sigma (fun x => range (s.lifts x))
  have hz : Z.card = ∑ x ∈ s.A, s.lifts x := by simp [Z, card_sigma]
  rw [← hz]
  apply card_bij (fun p _ => s.mass p.1 + p.2 * s.m)
  · intro p hp
    have ht := mem_range.mp (mem_sigma.mp hp).2
    change p.2 < s.q - s.level p.1 at ht
    exact mem_filter.mpr ⟨mem_range.mpr ((s.threshold _ _).mpr (by omega)), p.1, p.2, rfl⟩
  · rintro ⟨x,i⟩ h ⟨y,j⟩ k he
    obtain ⟨rfl,rfl⟩ := s.same (i := i) (j := j) (mem_sigma.mp h).1 (mem_sigma.mp k).1 he
    rfl
  · intro b hb
    obtain ⟨h,made⟩ := mem_filter.mp hb
    have low := mem_range.mp h
    obtain ⟨x,hx,t,rfl⟩ := s.transfer made (by omega)
    have l := (s.threshold x t).mp low
    refine ⟨⟨x,t⟩, mem_sigma.mpr ⟨hx,mem_range.mpr ?_⟩, rfl⟩
    change t < s.q - s.level x
    omega

theorem countD : s.A.card = s.D := by
  apply card_bij (fun x _ => s.mass x + s.lifts x * s.m)
  · intro x hx
    have he : s.level x + s.lifts x = s.q := Nat.add_sub_of_le (s.level_le hx)
    refine mem_filter.mpr ⟨mem_Ico.mpr ⟨?_,?_⟩,x,s.lifts x,rfl⟩
    · by_contra! lt
      have := (s.threshold _ _).mp lt
      omega
    · exact (s.next_threshold _ _).mpr (by omega)
  · intro x hx y hy he
    exact (s.same hx hy he).1
  · intro b hb
    obtain ⟨h,made⟩ := mem_filter.mp hb
    obtain ⟨lo,hi⟩ := mem_Ico.mp h
    obtain ⟨x,hx,t,rfl⟩ := s.transfer made hi
    have u := (s.next_threshold x t).mp hi
    have v := (s.threshold x t).not.mp (not_lt.mpr lo)
    have eq : t = s.lifts x := by unfold lifts; omega
    exact ⟨x,hx,by rw [eq]⟩

theorem total : s.L + ∑ x ∈ s.A, s.level x = s.q * s.D := by
  rw [← s.countL, ← sum_add_distrib]
  calc
    _ = ∑ _x ∈ s.A, s.q := by
      apply sum_congr rfl
      exact fun x h => Nat.sub_add_cancel (s.level_le h)
    _ = _ := by simp [s.countD, mul_comm]

end Window
end Apery
