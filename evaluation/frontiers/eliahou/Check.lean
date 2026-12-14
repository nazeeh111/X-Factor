import Families

open Finset
open scoped Classical

/-- An external statement in terms of membership and decompositions only. -/
theorem four_left (S : ℕ → Prop) (m c k b : ℕ)
    (hm : 1 < m) (hk : 2 ≤ k) (close : k ≤ 4) (hb : m + k < b) (hc : b < c)
    (zero : S 0) (add : ∀ x y, S x → S y → S (x+y))
    (least : ∀ x, 0 < x → S x → m ≤ x)
    (last : ¬ S (c - 1)) (all_ge : ∀ x, c ≤ x → S x)
    (generators : ∀ z < c,
      (0 < z ∧ S z ∧ ¬∃ x y, 0 < x ∧ 0 < y ∧ S x ∧ S y ∧ x + y = z) ↔
      z = m ∨ z = m+1 ∨ z = m+k ∨ z = b) :
    ((c+m-1)/m) *
      ((Ico c (c+m)).filter (fun z => ∃ x y, 0 < x ∧ 0 < y ∧ S x ∧ S y ∧ x+y = z)).card ≤
      4 * ((range c).filter S).card + (((c+m-1)/m)*m-c) := by
  let a := fun i : Fin 3 => if i = 0 then m+1 else if i = 1 then m+k else b
  have am : ∀ i, m < a i ∧ a i < c := by
    intro i
    unfold a
    split_ifs <;> omega
  have inj : Function.Injective a := by
    intro i j
    unfold a
    split_ifs <;> omega
  have aa (z : ℕ) : (∃ i, z = a i) ↔ z = m+1 ∨ z = m+k ∨ z = b := by
    constructor
    · rintro ⟨i,rfl⟩
      unfold a
      split_ifs <;> simp
    · rintro (e|e|e)
      · exact ⟨0,e⟩
      · exact ⟨1,e⟩
      · exact ⟨2,e⟩
  let q := (c+m-1)/m
  have div : q * m + (c+m-1)%m = c+m-1 := Nat.div_add_mod' _ _
  have rem := Nat.mod_lt (c+m-1) (show m > 0 by omega)
  let s : Apery.Window 3 :=
    ⟨m,c,a,q,q*m-c,by omega,by omega,am,by omega,by omega⟩
  have p : Apery.Presentation s S := by
    refine ⟨zero,fun {u v} => add u v,fun {u} => least u,last,all_ge,inj,?_⟩
    intro z lt
    exact (generators z lt).trans (or_congr_right (aa z).symm)
  have proved := Apery.four s p hm rfl (show m+k ≤ m+4 by omega)
  rw [s.semigroup_P p] at proved
  exact proved

#print axioms Apery.eliahou
#print axioms Apery.Window.spaced
#print axioms four_left
