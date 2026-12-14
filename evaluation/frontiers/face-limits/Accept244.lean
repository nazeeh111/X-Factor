import Cube244

/-!
A separate consumer of the conditional theorem. The specification counts
differing coordinates, checks each list decomposition, counts filtered visits,
and filters the zip of the path with its tail for internal edges.
-/

namespace Check244

abbrev V := Fin 9 → Bool
abbrev F := List (Fin 9 × Bool)

def neighbor (u v : V) : Prop :=
  ((List.finRange 9).filter fun i => u i != v i).length = 1

def ordered (p : List V) : Prop :=
  ∀ (l : List V) (u v : V) (r : List V), p = l ++ u :: v :: r →
    neighbor u v ∧ ∀ w ∈ r, ¬ neighbor u w

def path (p : List V) : Prop := p.Nodup ∧ ordered p

def matchesFace (f : F) (v : V) : Bool := f.all fun z => z.2 == v z.1

def visits (p : List V) (f : F) : Nat := (p.filter (matchesFace f)).length

def links (p : List V) (f : F) : Nat :=
  ((p.zip p.tail).filter fun e => matchesFace f e.1 && matchesFace f e.2).length

open Cube244

theorem adjacency (u v : V) : Adj u v ↔ neighbor u v := by
  unfold neighbor
  rw [show List.finRange 9 = dirs by decide]
  constructor
  · rintro ⟨i, hi, other⟩
    rw [← total_filter, ← total_one i 1]
    apply total_ext
    intro j _
    by_cases same : j = i
    · subst j
      simp [bne_iff_ne.mpr hi]
    · simp [same, other j same]
  · intro h
    obtain ⟨i, one⟩ := List.length_eq_one_iff.mp h
    have mem : i ∈ dirs.filter (fun j => u j != v j) := by rw [one]; simp
    refine ⟨i, bne_iff_ne.mp (List.mem_filter.mp mem).2, ?_⟩
    intro j hj
    apply Decidable.byContradiction
    intro diff
    have here : j ∈ dirs.filter (fun k => u k != v k) :=
      List.mem_filter.mpr ⟨dirs_full j, bne_iff_ne.mpr diff⟩
    rw [one, List.mem_singleton] at here
    exact hj here

theorem chordless_tail {u : V} {t : List V} (h : Chordless (u :: t)) : Chordless t := by
  cases t with
  | nil => trivial
  | cons v r =>
    rw [Chordless] at h
    exact h.2.2

theorem order_iff (p : List V) : Chordless p ↔ ordered p := by
  constructor
  · intro h l u v r eq
    subst p
    induction l with
    | nil =>
      rw [List.nil_append, Chordless] at h
      exact ⟨(adjacency u v).mp h.1, fun w hw hn => h.2.1 w hw ((adjacency u w).mpr hn)⟩
    | cons x l ih =>
      rw [List.cons_append] at h
      exact ih (chordless_tail h)
  · intro h
    match p with
    | [] => trivial
    | [_] => trivial
    | u :: v :: r =>
      have front := h [] u v r rfl
      have rest : ordered (v :: r) := by
        intro l x y t he
        exact h (u :: l) x y t (by rw [List.cons_append, he])
      rw [Chordless]
      exact ⟨(adjacency u v).mpr front.1, fun w hw ha => front.2 w hw ((adjacency u w).mp ha),
        (order_iff (v :: r)).mpr rest⟩

theorem path_iff (p : List V) : Induced p ↔ path p :=
  and_congr_right fun _ => order_iff p

theorem membership (f : F) (x : V) : inside f x = matchesFace f x := by
  apply Bool.eq_iff_iff.mpr
  simp only [inside, matchesFace, List.all_eq_true, beq_iff_eq]
  constructor <;> intro h z hz <;> exact (h z hz).symm

theorem zip_steps (p : List V) : steps p = p.zip p.tail := by
  match p with
  | [] => rfl
  | [_] => rfl
  | u :: v :: t =>
    rw [steps, zip_steps (v :: t)]
    rfl

theorem vertex_count (p : List V) (f : F) : vertices p f = visits p f := by
  unfold vertices visits
  rw [← total_filter]
  apply total_ext
  intro x _
  rw [membership]

theorem edge_count (p : List V) (f : F) : edges p f = links p f := by
  unfold edges links
  rw [zip_steps, ← total_filter]
  apply total_ext
  intro e _
  rw [membership, membership]

/-- Check the advertised type with the raw definitions of the two local assumptions. -/
theorem accepted
    (seven : ∀ p : List V, path p → ∀ f : F, (f.map Prod.fst).Nodup → f.length = 2 →
      57 ≤ visits p f → links p f ≤ 48)
    (four : ∀ p : List V, path p → ∀ f : F, (f.map Prod.fst).Nodup → f.length = 5 →
      visits p f ≤ 8)
    (p : List V) (hp : path p) : p.length - 1 ≤ 244 := by
  apply Cube244.edge_ceiling _ _ p ((path_iff p).mpr hp)
  · intro q hq f hf hl hv
    rw [vertex_count] at hv
    rw [edge_count]
    exact seven q ((path_iff q).mp hq) f hf hl hv
  · intro q hq f hf hl
    rw [vertex_count]
    exact four q ((path_iff q).mp hq) f hf hl

#print axioms Cube244.edge_ceiling
#print axioms Check244.accepted

/- Small controls with kernel reduction only. -/

local instance vertexEq : DecidableEq V := fun u v =>
  decidable_of_iff (∀ i, u i = v i) funext_iff.symm

local instance neighborDec (u v : V) : Decidable (neighbor u v) := by
  unfold neighbor
  infer_instance

local instance adjacent (u v : V) : Decidable (Adj u v) :=
  decidable_of_iff (neighbor u v) (adjacency u v).symm

def v₀ : V := fun _ => false
def v₁ : V := fun i => i == 0
def v₂ : V := fun i => i == 0 || i == 1
def v₃ : V := fun i => i == 0 || i == 1 || i == 2
def v₄ : V := fun i => i == 1 || i == 2
def v₅ : V := fun i => i == 1

def bend := [v₀,v₁,v₂,v₃,v₄]

theorem bend_ok : path bend := by
  rw [← path_iff]
  simp only [bend, Induced, Chordless, List.forall_mem_cons, List.forall_mem_nil,
    and_true, List.not_mem_nil, false_implies, implies_true]
  decide

/-- Counting links after filtering the path would invent a link between two runs. -/
theorem separated_runs :
    visits bend [(0,false),(8,false)] = 2 ∧
    links bend [(0,false),(8,false)] = 0 ∧
    edges bend [(0,false),(8,false)] ≠ vertices bend [(0,false),(8,false)] - 1 ∧
    visits bend [(0,true),(3,false),(4,false),(5,false),(6,false)] = 3 ∧
    links bend [(0,true),(3,false),(4,false),(5,false),(6,false)] = 2 ∧
    (steps bend).length = 4 ∧ uses bend 0 = 2 ∧ finish v₀ bend.tail = v₄ := by
  decide

theorem endpoint_controls : path [] ∧ path [v₀] ∧ path (bend.take 3) ∧
    edges [] [] = 0 ∧ edges [v₀] [] = 0 ∧ vertices [v₀] [] = 1 ∧
    uses (bend.take 3) 0 = 1 ∧ uses (bend.take 3) 1 = 1 := by
  have pref := (path_iff _).mp (((path_iff _).mpr bend_ok).take 3)
  refine ⟨(path_iff _).mp ?_, (path_iff _).mp ?_, pref, ?_⟩
  · simp [Induced, Chordless]
  · simp [Induced, Chordless]
  · decide

/-- Returning to the same vertex can pass the chord test alone. -/
theorem repeated_rejected :
    Chordless [v₀,v₁,v₀] ∧ ¬ path [v₀,v₁,v₀] := by
  rw [← path_iff]
  simp only [Induced, Chordless, List.forall_mem_cons, List.forall_mem_nil,
    and_true, List.not_mem_nil, false_implies, implies_true]
  decide

/-- Traversing three sides of a square has a chord between its endpoints. -/
theorem chord_rejected :
    [v₀,v₁,v₂,v₅].Nodup ∧ Adj v₀ v₁ ∧ Adj v₁ v₂ ∧ Adj v₂ v₅ ∧ ¬ path [v₀,v₁,v₂,v₅] := by
  rw [← path_iff]
  simp only [Induced, Chordless, List.forall_mem_cons, List.forall_mem_nil,
    and_true, List.not_mem_nil, false_implies, implies_true]
  decide

theorem repeated_pin_rejected :
    ¬ Valid [(0,true),(0,true)] ∧ ¬ Valid [(0,true),(0,false)] := by
  simp [Valid]

#print axioms Check244.bend_ok
#print axioms Check244.separated_runs
#print axioms Check244.endpoint_controls
#print axioms Check244.repeated_rejected
#print axioms Check244.chord_rejected
#print axioms Check244.repeated_pin_rejected

end Check244
