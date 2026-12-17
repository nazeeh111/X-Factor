import AcceptSeven
import Table

/-!
Restate all three stages with filtered visits, actual consecutive links
and the individual numerical rows, independently of Table.ceiling.
-/
namespace CheckTable

open Cube244 Check244

def published (k : Nat) : Nat :=
  [50,50,50,52,51,50,49,48,48,48,48,48,48,48,48,48].getD (k - 1) 0

theorem agree (k : Nat) (lo : 1 ≤ k) (hi : k ≤ 16) : published k = Table.ceiling k := by
  have test : ∀ j : Fin 16, published (j.val+1) = Table.ceiling (j.val+1) := by decide
  have w := test ⟨k - 1, by omega⟩
  change published (k - 1 + 1) = Table.ceiling (k - 1 + 1) at w
  rwa [Nat.sub_add_cancel lo] at w

/-- A numerical table hypothesis on any two different fixed coordinates. -/
def Input : Prop :=
  ∀ p : List V, path p → ∀ i j : Fin 9, i ≠ j → ∀ x y : Bool,
    let f : F := [(i,x), (j,y)]
    let k := visits p f - links p f
    1 ≤ k → k ≤ 16 → links p f ≤ published k

theorem translate (book : Input) : Table.Table7 := by
  intro p hp f valid length
  match f with
  | [] | [_] | _ :: _ :: _ :: _ => simp at length
  | [(i,x),(j,y)] =>
    have diff : i ≠ j := by simpa [Valid] using valid
    have row := book p ((path_iff p).mp hp) i j diff x y
    dsimp only
    rw [vertex_count, edge_count]
    intro lo hi
    rw [← agree _ lo hi]
    exact row lo hi

theorem initial (p : List V) (h : path p) : (p.zip p.tail).length ≤ 255 := by
  rw [← zip_steps, steps_length]
  exact Table.starting p ((path_iff p).mpr h)

theorem recovered (book : Input) (p : List V) (h : path p) : (p.zip p.tail).length ≤ 247 := by
  rw [← zip_steps, steps_length]
  exact Table.after_reading (translate book) p ((path_iff p).mpr h)

theorem revised (book : Input) (p : List V) (h : path p) : (p.zip p.tail).length ≤ 244 := by
  rw [← zip_steps, steps_length]
  exact Table.after_review (translate book) p ((path_iff p).mpr h)

/-- Increasing just row eight by one would admit these scalar counts.
This makes no assertion of a geometric construction. -/
theorem weakened : 57 - 49 = 8 ∧ 57 ≤ 64 ∧ published 8 < 49 ∧ 49 ≤ published 8 + 1 := by
  decide

#print axioms initial
#print axioms recovered
#print axioms revised
#print axioms weakened
end CheckTable
