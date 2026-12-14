import FourFace

/-!
What the reported seven-dimensional table contributes. The local numbers
are explicit hypotheses about restrictions of arbitrary induced paths.
The proof never runs a search on seven or nine dimensional masks.
-/

namespace Table
open Cube244

/-- Edge ceilings from Orland et al., v3 Appendix D.1 for 1 ≤ c ≤ 16.
Rows outside this range are never used. -/
def ceiling (c : Nat) : Nat :=
  if c ≤ 3 then 50 else if c = 4 then 52 else if c = 5 then 51
  else if c = 6 then 50 else if c = 7 then 49 else 48

/-- Inside a face, every nonempty run contributes one more vertex than
edge. Chordlessness ensures the runs have no other edges between them. -/
def Table7 : Prop :=
  ∀ p : List Vertex, Induced p → ∀ f : Face, Valid f → f.length = 2 →
    let c := vertices p f - edges p f
    1 ≤ c → c ≤ 16 → edges p f ≤ ceiling c

/-- The half-size property, kept separate from the edge table. -/
def Half7 : Prop :=
  ∀ p : List Vertex, Induced p → ∀ f : Face, Valid f → f.length = 2 →
    vertices p f ≤ 64

theorem half7_of_four (h4 : FourFace) : Half7 := by
  intro p hp f valid h
  have a := cap h4 hp valid (by omega)
  rw [h] at a
  exact a

theorem consecutive {p : List Vertex} {f : Face}
    (nonempty : 0 < vertices p f) : edges p f < vertices p f := by
  induction p with
  | nil => simp [vertices] at nonempty
  | cons x xs ih =>
    cases xs with
    | nil =>
      have e : edges [x] f = 0 := rfl
      omega
    | cons y ys =>
      have v : vertices (x :: y :: ys) f =
          (inside f x).toNat + vertices (y :: ys) f := by simp [vertices, total]
      have e : edges (x :: y :: ys) f =
          (inside f x && inside f y).toNat + edges (y :: ys) f := by
        simp [edges, total, steps]
      have tail : vertices (y :: ys) f = (inside f y).toNat + vertices ys f := by
        simp [vertices, total]
      by_cases h : 0 < vertices (y :: ys) f
      · specialize ih h
        cases hx : inside f x <;> cases hy : inside f y <;> simp [hx, hy] at v e <;> omega
      · have hy : inside f y = false := by
          cases hy : inside f y
          · rfl
          · simp [hy] at tail
            omega
        have empty : edges (y :: ys) f = 0 := by
          have z := degree_sum y ys f
          omega
        simp [hy, empty] at e
        omega

theorem table_implies_local (half : Half7) (table : Table7) : SevenFace := by
  intro p hp f hv hf dense
  have size := half p hp f hv hf
  have lt := consecutive (p := p) (f := f) (by omega)
  by_cases large : 16 < vertices p f - edges p f
  · omega
  · have row := table p hp f hv hf (by omega) (by omega)
    unfold ceiling at row
    repeat' first | omega | split at row

theorem original (h4 : FourFace) (p : List Vertex) (hp : Induced p) :
    p.length - 1 ≤ 255 := by
  have a : vertices p [] ≤ 256 := cap h4 hp (by simp [Valid]) (by decide)
  simp only [vertices_all] at a
  omega

/-- Every edge changing j lies on one side of the i cut when i ≠ j. -/
theorem transverse {p : List Vertex} (hp : Induced p) {i j : Dir} (different : i ≠ j) :
    crossing p [(i,false)] j + crossing p [(i,true)] j = uses p j := by
  unfold uses crossing
  rw [← total_add]
  apply total_ext
  intro e he
  have flip := no_double_flip (steps_adj hp.2 e he) different
  rcases flip with h | h
  · cases ha : e.1 i <;> simp [inside, ← h, ha]
  · simp [inside, h]

/-- Two specified coordinates cut the path into four seven-faces. -/
theorem pair_budget (half : Half7) (local7 : SevenFace)
    {p : List Vertex} (hp : Induced p) (long : 249 ≤ p.length)
    (i j : Dir) (ind : i ≠ j) :
    p.length - 1 ≤ 192 + uses p i + uses p j := by
  have valid (x y : Bool) : Valid [(j,y),(i,x)] := by
    simp [Valid, Ne.symm ind]
  have h (x y : Bool) : vertices p [(j,y),(i,x)] ≤ 64 := half p hp _ (valid x y) rfl
  have vertex : vertices p [(j,false),(i,false)] + vertices p [(j,true),(i,false)] +
      (vertices p [(j,false),(i,true)] + vertices p [(j,true),(i,true)]) = p.length := by
    have s := vertices_split p [] i false
    rw [vertices_all, vertices_split p [(i,false)] j false] at s
    simp only [Bool.not_false] at s
    rw [vertices_split p [(i,true)] j false] at s
    exact s.symm
  have cells (x y : Bool) : edges p [(j,y),(i,x)] ≤ 48 := by
    apply local7 p hp _ (valid x y) rfl
    have u := h false false
    have v := h false true
    have w := h true false
    have z := h true true
    cases x <;> cases y <;> omega
  have u := cells false false
  have v := cells false true
  have w := cells true false
  have z := cells true true
  have a := edges_split p [] i false
  have b := edges_split p [(i,false)] j false
  have c := edges_split p [(i,true)] j false
  have d := transverse hp ind
  simp only [edges_all, Bool.not_false] at a b c
  unfold uses at *
  omega

/-- Six fixed cuts suffice for the archived implication. Three disjoint
pairs, counted twice, and a triangle give each coordinate weight two. -/
theorem literature (half : Half7) (table : Table7) (p : List Vertex) (hp : Induced p) :
    p.length - 1 ≤ 247 := by
  by_cases h : 249 ≤ p.length
  · have pair := pair_budget half (table_implies_local half table) hp h
    have sum := uses_total hp
    simp only [dirs, total, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil] at sum
    have h0 := pair 0 1 (by decide)
    have h1 := pair 2 3 (by decide)
    have h2 := pair 4 5 (by decide)
    have h3 := pair 6 7 (by decide)
    have h4 := pair 7 8 (by decide)
    have h5 := pair 8 6 (by decide)
    omega
  · omega

/-- The unqualified initial bound and the two distinct table consequences. -/
theorem starting (p : List Vertex) (hp : Induced p) : p.length - 1 ≤ 255 :=
  original four_face p hp

theorem after_reading (h : Table7) (p : List Vertex) (hp : Induced p) :
    p.length - 1 ≤ 247 :=
  literature (half7_of_four four_face) h p hp

theorem after_review (h : Table7) (p : List Vertex) (hp : Induced p) :
    p.length - 1 ≤ 244 :=
  edge_ceiling_seven (table_implies_local (half7_of_four four_face) h) p hp

#print axioms starting
#print axioms after_reading
#print axioms after_review
#print axioms original
#print axioms table_implies_local
#print axioms literature

end Table
