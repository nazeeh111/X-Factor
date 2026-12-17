import FourFace
import Accept244

/-!
Acceptance for the strengthened result. The premise here refers directly
to two distinct coordinates, Boolean values, visits and links. It does
not mention the four-dimensional result.
-/

namespace CheckSeven

open Check244 Cube244

theorem seven_iff :
    SevenFace ↔
    ∀ (p : List V), path p → ∀ (i j : Fin 9), i ≠ j → ∀ (x y : Bool),
      57 ≤ visits p [(i,x),(j,y)] → links p [(i,x),(j,y)] ≤ 48 := by
  constructor
  · intro table p hp i j hij x y hv
    rw [← edge_count]
    apply table p ((path_iff p).mpr hp) _ (by simp [Valid, hij]) rfl
    rw [vertex_count]
    exact hv
  · intro table p hp f hf len hv
    match f with
    | [] | [_] | _ :: _ :: _ :: _ => simp at len
    | [(i,x),(j,y)] =>
      have hij : i ≠ j := by simpa [Valid] using hf
      rw [vertex_count] at hv
      rw [edge_count]
      exact table p ((path_iff p).mp hp) i j hij x y hv

theorem cap_from_path (p : List V) (hp : path p) (f : F)
    (distinct : (f.map Prod.fst).Nodup) (five : f.length = 5) : visits p f ≤ 8 := by
  rw [← vertex_count]
  exact Cube244.four_face p ((path_iff p).mpr hp) f distinct five

theorem accepted
    (table : ∀ (q : List V), path q → ∀ (i j : Fin 9), i ≠ j → ∀ (x y : Bool),
      57 ≤ visits q [(i,x),(j,y)] → links q [(i,x),(j,y)] ≤ 48)
    (p : List V) (hp : path p) : p.length - 1 ≤ 244 :=
  Cube244.edge_ceiling_seven (seven_iff.mpr table) p ((path_iff p).mpr hp)

theorem accepted_links
    (table : ∀ (q : List V), path q → ∀ (i j : Fin 9), i ≠ j → ∀ (x y : Bool),
      57 ≤ visits q [(i,x),(j,y)] → links q [(i,x),(j,y)] ≤ 48)
    (p : List V) (hp : path p) : (p.zip p.tail).length ≤ 244 := by
  rw [← zip_steps, steps_length]
  exact CheckSeven.accepted table p hp

#check Cube244.edge_ceiling_seven
#check CheckSeven.accepted
#print axioms Cube244.four_face
#print axioms Cube244.edge_ceiling_seven
#print axioms CheckSeven.seven_iff
#print axioms CheckSeven.cap_from_path
#print axioms CheckSeven.accepted
#print axioms CheckSeven.accepted_links

/- Controls on a translated 4-face with unsorted, nonconsecutive free axes. -/

local instance vertexEq : DecidableEq V := fun u v =>
  decidable_of_iff (∀ i, u i = v i) funext_iff.symm

local instance neighborDec (u v : V) : Decidable (neighbor u v) := by
  unfold neighbor
  infer_instance

local instance adjacent (u v : V) : Decidable (Adj u v) :=
  decidable_of_iff (neighbor u v) (adjacency u v).symm

def face : F := [(8,true),(1,true),(4,false),(3,true),(6,false)]

def point (a b c d : Bool) : V := fun i =>
  if i = 7 then a else if i = 2 then b else if i = 5 then c else if i = 0 then d
  else i == 1 || i == 3 || i == 8

/-- The transition sequence 7,2,5,7,0,2,7 is induced and meets the cap exactly. -/
def tight : List V := [
  point false false false false,
  point true  false false false,
  point true  true  false false,
  point true  true  true  false,
  point false true  true  false,
  point false true  true  true,
  point false false true  true,
  point true  false true  true]

theorem sharp :
    path tight ∧ (face.map Prod.fst).Nodup ∧ face.length = 5 ∧ visits tight face = 8 ∧
    links tight face = 7 ∧ ¬ visits tight face ≤ 7 := by
  rw [← path_iff]
  simp only [tight, Induced, Chordless, List.forall_mem_cons, List.forall_mem_nil,
    and_true, List.not_mem_nil, false_implies, implies_true]
  decide

/-- An ordinary nonrepeating path can exceed the cap when chords are allowed. -/
def walk : List V := [
  point false false false false,
  point true  false false false,
  point true  true  false false,
  point false true  false false,
  point false true  true  false,
  point true  true  true  false,
  point true  false true  false,
  point false false true  false,
  point false false true  true]

theorem chord_matters :
    walk.Nodup ∧ ((walk.zip walk.tail).all fun e => decide (neighbor e.1 e.2)) = true ∧
    ¬ path walk ∧ visits walk face = 9 := by
  rw [← path_iff]
  simp only [walk, Induced, Chordless, List.forall_mem_cons, List.forall_mem_nil,
    and_true, List.not_mem_nil, false_implies, implies_true]
  decide

#print axioms CheckSeven.sharp
#print axioms CheckSeven.chord_matters

end CheckSeven
