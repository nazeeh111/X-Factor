import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Finset.Interval
import Mathlib.Data.Finset.Range
import Mathlib.Data.Fintype.Pi
import Mathlib.Data.Nat.ModEq
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Order.Interval.Finset.Nat
import Mathlib.Order.PiLex
import Mathlib.Algebra.Order.Monoid.Lex
import Mathlib.Algebra.Order.Group.PiLex

open Finset
open scoped Classical
noncomputable section

namespace Apery
variable {n : ℕ}

abbrev V (n : ℕ) := Fin n → ℕ

/-- A finite left generating list, with the multiplicity kept separate. -/
structure Window (n : ℕ) where
  m : ℕ
  c : ℕ
  a : V n
  q : ℕ
  ρ : ℕ
  pos : 0 < m
  tall : m < c
  generators : ∀ i, m < a i ∧ a i < c
  depth : c + ρ = q * m
  pad : ρ < m

namespace Window

variable (s : Window n)

def mass (x : V n) : ℕ := ∑ i, x i * s.a i

def raw (x : V n) : ℕ := ∑ i, x i * (s.a i % s.m)

/-- All generated left elements, and generated elements in the threshold interval. -/
def made (b : ℕ) : Prop := ∃ (x : V n) (h : ℕ), b = s.mass x + h * s.m

def L : ℕ := ((range s.c).filter s.made).card

def D : ℕ := ((Ico s.c (s.c + s.m)).filter s.made).card

/-- All small reachable residues have a short expansion without overflow.
One exceptional generator may have an arbitrary residue. -/
def Cover : Prop :=
  ∃ j : Fin n, ∀ i : Fin n, i ≠ j → ∀ x : V n,
    s.mass x % s.m < s.a i % s.m →
      ∃ y : V n, s.raw y = s.mass x % s.m ∧ s.mass y ≤ 3 * s.m + s.raw y

def priority (x : V n) : Lex (ℕ × Lex (ℕ × Lex (V n))) :=
  toLex (s.mass x, toLex (s.raw x, toLex x))

theorem mass_add (x y : V n) : s.mass (x + y) = s.mass x + s.mass y := by
  simp [mass, add_mul, sum_add_distrib]

theorem raw_add (x y : V n) : s.raw (x + y) = s.raw x + s.raw y := by
  simp [raw, add_mul, sum_add_distrib]

theorem raw_mod (x : V n) : s.mass x % s.m = s.raw x % s.m := by
  have h : s.mass x = s.raw x + (∑ i, x i * (s.a i / s.m)) * s.m := by
    unfold mass raw
    rw [sum_mul, ← sum_add_distrib]
    apply sum_congr rfl
    intro i _
    rw [mul_assoc, ← mul_add, add_comm (s.a i % s.m), Nat.div_add_mod']
  rw [h, Nat.add_mul_mod_self_right]

theorem coord (x : V n) (i : Fin n) : x i * s.a i ≤ s.mass x :=
  single_le_sum (f := fun j => x j * s.a j) (fun _ _ => Nat.zero_le _) (mem_univ i)

theorem priority_iff (x y : V n) :
    s.priority x ≤ s.priority y ↔
      s.mass x < s.mass y ∨ (s.mass x = s.mass y ∧
        (s.raw x < s.raw y ∨ (s.raw x = s.raw y ∧ toLex x ≤ toLex y))) := by
  simp only [priority, Prod.Lex.toLex_le_toLex]

theorem pr_inj : Function.Injective s.priority := by
  intro x y H
  exact congrArg (fun z => ofLex (ofLex (ofLex z).2).2) H

def normal (x : V n) : Prop :=
  ∀ y, s.mass x % s.m = s.mass y % s.m → s.priority x ≤ s.priority y

theorem down {x y : V n} (hx : s.normal x) (le : y ≤ x) : s.normal y := by
  intro z hz
  let t := x - y
  have add : y + t = x := by
    funext i
    exact Nat.add_sub_of_le (le i)
  have h := hx (z + t) (by
    rw [← add, s.mass_add, s.mass_add, Nat.add_mod, hz, ← Nat.add_mod])
  rw [← add, priority_iff, s.mass_add, s.mass_add, s.raw_add, s.raw_add] at h
  rw [priority_iff]
  rcases h with h | ⟨e, h|⟨r,h⟩⟩
  · exact .inl (Nat.lt_of_add_lt_add_right h)
  · exact .inr ⟨Nat.add_right_cancel e, .inl (Nat.lt_of_add_lt_add_right h)⟩
  · refine .inr ⟨Nat.add_right_cancel e, .inr ⟨Nat.add_right_cancel r, ?_⟩⟩
    have lt : ¬ toLex z < toLex y := by
      rintro ⟨i, same, less⟩
      exact (not_lt_of_ge h) ⟨i, fun j hj => congrArg (· + t j) (same j hj),
        Nat.add_lt_add_right less (t i)⟩
    exact le_of_not_gt lt

def box : Finset (V n) := Fintype.piFinset fun _ => range (s.c + s.m)

def A : Finset (V n) := s.box.filter (fun x => s.mass x < s.c + s.m ∧ s.normal x)

theorem inBox {x : V n} (hx : s.mass x < s.c + s.m) : x ∈ s.box := by
  apply Fintype.mem_piFinset.mpr
  intro i
  have ha := (s.generators i).1
  exact mem_range.mpr (lt_of_le_of_lt
    (le_trans (Nat.le_mul_of_pos_right _ (by omega)) (s.coord x i)) hx)

theorem mem {x : V n} : x ∈ s.A ↔ s.mass x < s.c + s.m ∧ s.normal x :=
  mem_filter.trans ⟨fun h => h.2, fun h => ⟨s.inBox h.1, h⟩⟩

theorem select (x : V n) (hx : s.mass x < s.c + s.m) :
    ∃ y ∈ s.A, s.mass y % s.m = s.mass x % s.m ∧ s.mass y ≤ s.mass x := by
  let candidates := s.box.filter (fun y => s.mass y % s.m = s.mass x % s.m)
  have h : x ∈ candidates := mem_filter.mpr ⟨s.inBox hx, rfl⟩
  obtain ⟨y, hy, best⟩ := exists_min_image candidates s.priority ⟨x,h⟩
  have eq := (mem_filter.mp hy).2
  have le : s.mass y ≤ s.mass x := by
    rcases (s.priority_iff _ _).mp (best x h) with a | ⟨a,_⟩ <;> omega
  refine ⟨y, s.mem.mpr ⟨by omega, ?_⟩, eq, le⟩
  intro z hz
  by_cases lt : s.mass z < s.c + s.m
  · exact best z (mem_filter.mpr ⟨s.inBox lt, hz.symm.trans eq⟩)
  · exact (s.priority_iff _ _).mpr (.inl (by omega))

theorem unique {x y : V n} (hx : x ∈ s.A) (hy : y ∈ s.A)
    (h : s.mass x % s.m = s.mass y % s.m) : x = y :=
  s.pr_inj (le_antisymm ((s.mem.mp hx).2 y h) ((s.mem.mp hy).2 x h.symm))

end Window
end Apery
