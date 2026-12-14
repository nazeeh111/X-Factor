import Reflection

open Finset
open scoped Classical
noncomputable section
namespace Apery

def split (S : ℕ → Prop) (z : ℕ) : Prop :=
  ∃ u v : ℕ, 0 < u ∧ 0 < v ∧ S u ∧ S v ∧ u + v = z

def primitive (S : ℕ → Prop) (z : ℕ) : Prop := 0 < z ∧ S z ∧ ¬split S z

def left (S : ℕ → Prop) (c : ℕ) := (range c).filter S
def atoms (S : ℕ → Prop) (c : ℕ) := (range c).filter (primitive S)
def thresholdSums (S : ℕ → Prop) (c m : ℕ) := (Ico c (c + m)).filter (split S)

/-- Ordinary semigroup hypotheses. The list gives exactly the other left primitives. -/
structure Presentation {n : ℕ} (s : Window n) (S : ℕ → Prop) : Prop where
  zero : S 0
  add : ∀ {u v}, S u → S v → S (u + v)
  least : ∀ {u}, 0 < u → S u → s.m ≤ u
  last : ¬ S (s.c - 1)
  large : ∀ u, s.c ≤ u → S u
  unique : Function.Injective s.a
  prim : ∀ z < s.c, primitive S z ↔ z = s.m ∨ ∃ i, z = s.a i

namespace Window
variable {n : ℕ} (s : Window n)

theorem times {S : ℕ → Prop} (h : Presentation s S) {u : ℕ} (hu : S u) (k : ℕ) :
    S (k*u) := by
  induction k with
  | zero => simpa using h.zero
  | succ k ih => rw [Nat.succ_mul]; exact h.add ih hu

theorem mass_single (i : Fin n) : s.mass (Pi.single i 1) = s.a i := by
  simp [mass, Pi.single_apply]

theorem made_m : s.made s.m := ⟨0,1,by simp [mass]⟩
theorem made_a (i : Fin n) : s.made (s.a i) :=
  ⟨Pi.single i 1,0,by simp [mass_single]⟩

theorem made_add {u v} (hu : s.made u) (hv : s.made v) : s.made (u+v) := by
  obtain ⟨x,j,rfl⟩ := hu
  obtain ⟨y,k,rfl⟩ := hv
  exact ⟨x+y,j+k,by rw [mass_add, add_mul]; omega⟩

theorem generated {S : ℕ → Prop} (h : Presentation s S) {u : ℕ} (hu : s.made u) :
    S u := by
  obtain ⟨x,k,rfl⟩ := hu
  have hm := ((h.prim s.m s.tall).mpr (.inl rfl)).2.1
  apply h.add _ (s.times h hm k)
  unfold mass
  apply sum_induction _ _ (fun _ _ p q => h.add p q) h.zero
  intro i _
  have hi := ((h.prim _ (s.generators i).2).mpr (.inr ⟨i,rfl⟩)).2.1
  exact s.times h hi _

theorem left_generated {S : ℕ → Prop} (h : Presentation s S)
    {u : ℕ} (small : u < s.c) (hu : S u) : s.made u := by
  induction u using Nat.strong_induction_on with
  | ind u ih =>
    by_cases pos : 0 < u
    · by_cases e : split S u
      · obtain ⟨a,b,pa,pb,sa,sb,rfl⟩ := e
        exact s.made_add (ih a (by omega) (by omega) sa) (ih b (by omega) (by omega) sb)
      · rcases (h.prim u small).mp ⟨pos,hu,e⟩ with rfl | ⟨i,rfl⟩
        · exact s.made_m
        · exact s.made_a i
    · exact ⟨0,0,by simp [mass]; omega⟩

theorem large_splits {u : ℕ} (high : s.c ≤ u) (made : s.made u) : split s.made u := by
  have tall := s.tall
  have pos := s.pos
  obtain ⟨x,k,rfl⟩ := made
  cases k with
  | succ k =>
    rw [Nat.succ_mul] at *
    exact ⟨s.mass x+k*s.m, s.m, by omega, pos, ⟨x,k,rfl⟩, s.made_m, by omega⟩
  | zero =>
    simp only [zero_mul,add_zero] at *
    have hx : ∃ i, x i ≠ 0 := by
      by_contra! z
      simp [mass,z] at high
      omega
    obtain ⟨i,ne⟩ := hx
    let v := Function.update x i (x i-1)
    have hv : x = v + Pi.single i 1 := by
      funext j
      by_cases h : j = i
      · subst j
        simp [v,Nat.sub_add_cancel (Nat.one_le_iff_ne_zero.mpr ne)]
      · simp [v,h]
    have w : s.mass x = s.mass v + s.a i := by
      conv => lhs; rw [hv, mass_add, mass_single]
    have ha := s.generators i
    exact ⟨s.mass v,s.a i,by omega,by omega,⟨v,0,by simp⟩,s.made_a i,w.symm⟩

theorem semigroup_L {S : ℕ → Prop} (h : Presentation s S) : (left S s.c).card = s.L := by
  unfold left L
  congr 1
  ext z
  simp only [mem_filter,mem_range]
  exact ⟨fun ⟨hz,su⟩ => ⟨hz,s.left_generated h hz su⟩, fun ⟨hz,u⟩ => ⟨hz,s.generated h u⟩⟩

theorem semigroup_D {S : ℕ → Prop} (h : Presentation s S) :
    (thresholdSums S s.c s.m).card = s.D := by
  unfold thresholdSums D
  congr 1
  ext z
  simp only [mem_filter,mem_Ico]
  constructor
  · rintro ⟨⟨lo,hi⟩,u,v,pu,pv,su,sv,rfl⟩
    have := h.least pu su
    have := h.least pv sv
    exact ⟨⟨lo,hi⟩,s.made_add (s.left_generated h (by omega) su) (s.left_generated h (by omega) sv)⟩
  · rintro ⟨b,gen⟩
    obtain ⟨u,v,pu,pv,hu,hv,e⟩ := s.large_splits b.1 gen
    exact ⟨b,u,v,pu,pv,s.generated h hu,s.generated h hv,e⟩

theorem semigroup_P {S : ℕ → Prop} (h : Presentation s S) : (atoms S s.c).card = n + 1 := by
  have eq : atoms S s.c = insert s.m (univ.image s.a) := by
    ext z
    simp only [atoms,mem_filter,mem_range,mem_insert,mem_image,mem_univ,true_and]
    constructor
    · rintro ⟨lt,prim⟩
      rcases (h.prim z lt).mp prim with e | ⟨i,e⟩
      · exact .inl e
      · exact .inr ⟨i,e.symm⟩
    · rintro (rfl | ⟨i,rfl⟩)
      · exact ⟨s.tall,(h.prim s.m s.tall).mpr (.inl rfl)⟩
      · have hi := (s.generators i).2
        exact ⟨hi,(h.prim _ hi).mpr (.inr ⟨i,rfl⟩)⟩
  have hm : s.m ∉ univ.image s.a := by
    intro e
    obtain ⟨i,_,eq⟩ := mem_image.mp e
    exact (s.generators i).1.ne eq.symm
  rw [eq,card_insert_of_notMem hm,card_image_of_injective _ h.unique,card_univ,Fintype.card_fin]

end Window

/-- The inequality uses actual left elements, primitives, and decomposable threshold elements. -/
theorem eliahou {n : ℕ} (s : Window n) {S : ℕ → Prop} (h : Presentation s S) (cover : s.Cover) :
    s.q * (thresholdSums S s.c s.m).card ≤
      (atoms S s.c).card * (left S s.c).card + s.ρ := by
  rw [s.semigroup_D h, s.semigroup_P h, s.semigroup_L h]
  exact s.nonnegative cover

end Apery
