import Carries

open Finset
open scoped Classical
noncomputable section

namespace Apery
variable {n : ℕ}

namespace Window

variable (s : Window n)

open Function

def row (i : Fin n) (x : V n) :=
  (range (s.c + s.m)).filter (fun t => update x i t ∈ s.A)

def width (i : Fin n) (x : V n) := (s.row i x).sup id

def flip (i : Fin n) (x : V n) := update x i (s.width i x - x i)

theorem extent (i : Fin n) {x : V n} (hx : x ∈ s.A) :
    x i ≤ s.width i x ∧ update x i (s.width i x) ∈ s.A := by
  have u : x i ∈ s.row i x := by
    have h := (Fintype.mem_piFinset.mp (s.inBox (s.mem.mp hx).1)) i
    exact mem_filter.mpr ⟨h, by simpa only [update_eq_self] using hx⟩
  obtain ⟨k,hk,eq⟩ := exists_mem_eq_sup _ ⟨_,u⟩ id
  refine ⟨le_sup (f := id) u, ?_⟩
  unfold width
  rw [eq]
  exact (mem_filter.mp hk).2

theorem flip_twice (i : Fin n) (x : V n) (hx : x ∈ s.A) :
    s.flip i (s.flip i x) = x := by
  have r : s.row i (s.flip i x) = s.row i x := by
    simp only [row, flip, update_idem]
  have u : s.width i (s.flip i x) = s.width i x := by simp only [width, r]
  change update (s.flip i x) i (s.width i (s.flip i x) - s.flip i x i) = x
  rw [u]
  simp only [flip, update_self, update_idem, Nat.sub_sub_self (s.extent i hx).1, update_eq_self]

theorem flip_mass (i : Fin n) (x : V n) (hx : x ∈ s.A) :
    s.mass (s.flip i x) + x i * s.a i = s.mass (update x i (s.width i x)) := by
  have e : s.flip i x + Pi.single i (x i) = update x i (s.width i x) := by
    funext k
    by_cases h : k = i
    · subst k
      simp [flip, Nat.sub_add_cancel (s.extent i hx).1]
    · simp [flip,h]
  rw [← e, s.mass_add]
  simp [mass,Pi.single_apply]

theorem flip_mem (i : Fin n) (x : V n) (hx : x ∈ s.A) : s.flip i x ∈ s.A := by
  have g := (s.mem.mp (s.extent i hx).2)
  have f := s.flip_mass i x hx
  apply s.mem.mpr
  refine ⟨by omega, s.down g.2 ?_⟩
  intro k
  by_cases h : k = i <;> simp [flip,h]

theorem reflect (i : Fin n) : ∑ x ∈ s.A, s.axis x i ≤ s.L := by
  calc
    _ ≤ ∑ x ∈ s.A, s.lifts (s.flip i x) := by
      apply sum_le_sum
      intro x hx
      have h := s.level_le (s.extent i hx).2
      unfold level at h
      rw [← s.flip_mass i x hx, add_right_comm (s.mass (s.flip i x))] at h
      have g := le_trans (Nat.div_add_div_le_add_div) h
      unfold axis lifts level
      omega
    _ = ∑ x ∈ s.A, s.lifts x :=
      sum_nbij' (s.flip i) (s.flip i) (s.flip_mem i) (s.flip_mem i)
        (s.flip_twice i) (s.flip_twice i) (fun _ _ => rfl)
    _ = _ := s.countL

/-- Eliahou nonnegativity for every window satisfying the small-residue criterion. -/
theorem nonnegative (h : s.Cover) : s.q * s.D ≤ (n + 1) * s.L + s.ρ := by
  have h1 : (∑ x ∈ s.A, ∑ i, s.axis x i) ≤ n * s.L := by
    rw [sum_comm]
    have hh := sum_le_sum (s := univ) (fun (i : Fin n) _ => s.reflect i)
    simpa using hh
  have h2 := s.aggregate h
  have h3 := s.total
  rw [Nat.succ_mul]
  omega

end Window
end Apery
