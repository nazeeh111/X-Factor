import Std

/-!
A conditional edge bound for induced paths in the binary 9-cube.

The only local assumptions are `SevenFace` and `FourFace` below. Neither is
postulated as an axiom. They are arguments of the public theorem `edge_ceiling`.
-/

namespace Cube244

abbrev Dir := Fin 9
abbrev Vertex := Dir → Bool
abbrev Face := List (Dir × Bool)

/-- Adjacent vertices differ in exactly one coordinate. -/
def Adj (u v : Vertex) : Prop :=
  ∃ i, u i ≠ v i ∧ ∀ j, j ≠ i → u j = v j

/-- At each position the next vertex is adjacent and every later one is not. -/
def Chordless : List Vertex → Prop
  | [] => True
  | [_] => True
  | u :: v :: t => Adj u v ∧ (∀ w ∈ t, ¬ Adj u w) ∧ Chordless (v :: t)

/-- The list order gives the path order. Repeated vertices are forbidden. -/
def Induced (p : List Vertex) : Prop := p.Nodup ∧ Chordless p

/-- Consecutive pairs, each in traversal order, with no wraparound. -/
def steps : List Vertex → List (Vertex × Vertex)
  | [] => []
  | [_] => []
  | u :: v :: t => (u,v) :: steps (v :: t)

/-- Each fixed coordinate occurs once. A list of length k fixes k bits. -/
def Valid (f : Face) : Prop := (f.map Prod.fst).Nodup

def inside (f : Face) (x : Vertex) : Bool :=
  f.all fun a => x a.1 == a.2

def total {α : Type} (xs : List α) (w : α → Nat) : Nat := (xs.map w).sum

def vertices (p : List Vertex) (f : Face) : Nat :=
  total p fun x => (inside f x).toNat

def edges (p : List Vertex) (f : Face) : Nat :=
  total (steps p) fun e => (inside f e.1 && inside f e.2).toNat

/-- Table implication on the restriction to any coordinate 7-face. -/
def SevenFace : Prop :=
  ∀ (p : List Vertex), Induced p → ∀ (f : Face), Valid f → f.length = 2 →
    57 ≤ vertices p f → edges p f ≤ 48

/-- Half-size cap on the restriction to any coordinate 4-face. -/
def FourFace : Prop :=
  ∀ (p : List Vertex), Induced p → ∀ (f : Face), Valid f → f.length = 5 →
    vertices p f ≤ 8

/- Prefixes and actual path edges. -/

theorem Chordless.take {p : List Vertex} (h : Chordless p) (n : Nat) :
    Chordless (p.take n) := by
  induction n generalizing p with
  | zero => simp [Chordless]
  | succ n ih =>
    match p with
    | [] => simp [Chordless]
    | [u] => simp [Chordless]
    | u :: v :: t =>
      rw [Chordless] at h
      have tail := ih h.2.2
      cases n with
      | zero => simp [Chordless]
      | succ n =>
        rw [List.take_succ_cons, List.take_succ_cons, Chordless]
        rw [List.take_succ_cons] at tail
        exact ⟨h.1, fun w hw => h.2.1 w (List.mem_of_mem_take hw), tail⟩

theorem Induced.take {p : List Vertex} (hp : Induced p) (n : Nat) :
    Induced (p.take n) :=
  ⟨hp.1.sublist (List.take_sublist n p), hp.2.take n⟩

theorem steps_length (p : List Vertex) : (steps p).length = p.length - 1 := by
  match p with
  | [] => rfl
  | [_] => rfl
  | u :: v :: t =>
    rw [steps, List.length_cons, steps_length (v :: t)]
    simp

theorem steps_adj {p : List Vertex} (h : Chordless p) :
    ∀ e ∈ steps p, Adj e.1 e.2 := by
  match p with
  | [] => simp [steps]
  | [_] => simp [steps]
  | u :: v :: t =>
    rw [Chordless] at h
    rw [steps, List.forall_mem_cons]
    exact ⟨h.1, steps_adj h.2.2⟩

/- Finite sums used in both double counts. -/

section Sums
variable {α β : Type}

@[simp] theorem total_nil (w : α → Nat) : total [] w = 0 := rfl

@[simp] theorem total_cons (x : α) (xs : List α) (w : α → Nat) :
    total (x :: xs) w = w x + total xs w := by simp [total]

theorem total_ext {xs : List α} {f g : α → Nat} (h : ∀ x ∈ xs, f x = g x) :
    total xs f = total xs g := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [List.forall_mem_cons] at h
    rw [total_cons, total_cons, h.1, ih h.2]

@[simp] theorem total_const (xs : List α) (n : Nat) :
    total xs (fun _ => n) = xs.length * n := by
  induction xs with
  | nil => simp
  | cons x xs ih => simp [ih, Nat.succ_mul, Nat.add_comm]

theorem total_add (xs : List α) (f g : α → Nat) :
    total xs (fun x => f x + g x) = total xs f + total xs g := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [total_cons, total_cons, total_cons, ih]
    omega

theorem total_lower {xs : List α} {f : α → Nat} {n : Nat} (h : ∀ x ∈ xs, n ≤ f x) :
    xs.length * n ≤ total xs f := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    rw [List.forall_mem_cons] at h
    rw [total_cons, List.length_cons, Nat.succ_mul]
    have := ih h.2
    omega

theorem total_swap (xs : List α) (ys : List β) (f : α → β → Nat) :
    total xs (fun x => total ys (fun y => f x y)) =
      total ys (fun y => total xs (fun x => f x y)) := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp only [total_cons, total_add, ih]

theorem total_filter (xs : List α) (f : α → Bool) :
    total xs (fun x => (f x).toNat) = (xs.filter f).length := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [total_cons, List.filter_cons, ih]
    cases f x <;> simp [Nat.add_comm]

end Sums

def dirs : List Dir := [0,1,2,3,4,5,6,7,8]

theorem dirs_length : dirs.length = 9 := rfl
theorem dirs_nodup : dirs.Nodup := by decide
theorem dirs_full : ∀ i : Dir, i ∈ dirs := by decide

theorem total_one (d : Dir) (n : Nat) :
    total dirs (fun i => if i = d then n else 0) = n := by
  suffices ∀ xs : List Dir, xs.Nodup →
      total xs (fun i => if i = d then n else 0) = (if d ∈ xs then n else 0) by
    rw [this dirs dirs_nodup, if_pos (dirs_full d)]
  intro xs hn
  induction xs with
  | nil => simp
  | cons i xs ih =>
    rw [List.nodup_cons] at hn
    rw [total_cons, ih hn.2]
    by_cases h : i = d
    · subst i
      simp [hn.1]
    · simp [h, Ne.symm h]

/-- Edges internal to the face that change coordinate i. -/
def crossing (p : List Vertex) (f : Face) (i : Dir) : Nat :=
  total (steps p) fun e =>
    (inside f e.1 && inside f e.2 && (e.1 i != e.2 i)).toNat

def uses (p : List Vertex) (i : Dir) : Nat := crossing p [] i

theorem crossings_total {p : List Vertex} (hp : Induced p) (f : Face) :
    total dirs (crossing p f) = edges p f := by
  unfold crossing edges
  rw [total_swap]
  apply total_ext
  intro e he
  obtain ⟨d, hd, other⟩ := steps_adj hp.2 e he
  rw [← total_one d (inside f e.1 && inside f e.2).toNat]
  apply total_ext
  intro i _
  by_cases hi : i = d
  · subst i
    simp [bne_iff_ne.mpr hd]
  · simp [hi, other i hi]

@[simp] theorem vertices_all (p : List Vertex) : vertices p [] = p.length := by
  simp [vertices, inside]

@[simp] theorem edges_all (p : List Vertex) : edges p [] = p.length - 1 := by
  simp [edges, inside, steps_length]

theorem uses_total {p : List Vertex} (hp : Induced p) :
    total dirs (uses p) = p.length - 1 := by
  unfold uses
  rw [crossings_total hp, edges_all]

/- Splitting a coordinate face by another bit. -/

theorem inside_cons (f : Face) (i : Dir) (b : Bool) (x : Vertex) :
    inside ((i,b) :: f) x = ((x i == b) && inside f x) := by
  simp [inside]

theorem vertices_split (p : List Vertex) (f : Face) (i : Dir) (b : Bool) :
    vertices p f = vertices p ((i,b) :: f) + vertices p ((i,!b) :: f) := by
  unfold vertices
  rw [← total_add]
  apply total_ext
  intro x _
  rw [inside_cons, inside_cons]
  cases x i <;> cases b <;> simp

theorem edges_split (p : List Vertex) (f : Face) (i : Dir) (b : Bool) :
    edges p f = edges p ((i,b) :: f) + edges p ((i,!b) :: f) + crossing p f i := by
  unfold edges crossing
  rw [← total_add, ← total_add]
  apply total_ext
  intro e _
  simp only [inside_cons]
  cases e.1 i <;> cases e.2 i <;> cases b <;> simp

theorem inside_perm {f g : Face} (h : f.Perm g) (x : Vertex) :
    inside f x = inside g x := by
  apply Bool.eq_iff_iff.mpr
  simp only [inside, List.all_eq_true]
  constructor
  · exact fun a y hy => a y (h.mem_iff.mpr hy)
  · exact fun a y hy => a y (h.mem_iff.mp hy)

theorem vertices_perm {f g : Face} (p : List Vertex) (h : f.Perm g) :
    vertices p f = vertices p g := by
  unfold vertices
  apply total_ext
  intro x _
  rw [inside_perm h]

theorem valid_cons {i : Dir} {b : Bool} {f : Face} :
    Valid ((i,b) :: f) ↔ i ∉ f.map Prod.fst ∧ Valid f := by
  simp [Valid]

/-- Decide existential questions by enumerating the nine coordinates. -/
def exists_dir (P : Dir → Prop) [DecidablePred P] : Decidable (∃ i, P i) :=
  decidable_of_iff (dirs.any (fun i => decide (P i)) = true) (by
    rw [List.any_eq_true]
    constructor
    · rintro ⟨i, _, hi⟩
      exact ⟨i, of_decide_eq_true hi⟩
    · rintro ⟨i, hi⟩
      exact ⟨i, dirs_full i, decide_eq_true hi⟩)

theorem fresh {f : Face} (h : f.length < 5) : ∃ i : Dir, i ∉ f.map Prod.fst := by
  let xs := f.map Prod.fst
  let occ := fun i : Dir => total xs (fun j => if i = j then 1 else 0)
  have sum : total dirs occ = f.length := by
    unfold occ
    rw [total_swap]
    simp [total_one, xs]
  have pos (i : Dir) (ys : List Dir) (hi : i ∈ ys) :
      1 ≤ total ys (fun j => if i = j then 1 else 0) := by
    induction ys with
    | nil => contradiction
    | cons j ys ih =>
      rw [total_cons]
      by_cases eq : i = j
      · simp [eq]
      · rw [if_neg eq, Nat.zero_add]
        exact ih ((List.mem_cons.mp hi).resolve_left eq)
  letI := exists_dir (fun i => i ∉ xs)
  by_cases ex : ∃ i : Dir, i ∉ xs
  · exact ex
  · have lower : ∀ i ∈ dirs, 1 ≤ occ i :=
      fun i _ => pos i xs (Decidable.byContradiction (fun hi => ex ⟨i,hi⟩))
    have := total_lower lower
    rw [dirs_length, sum] at this
    omega

/-- Extend a face to 4-faces, keeping track of the factor of two at each split. -/
theorem cap_aux (h4 : FourFace) {p : List Vertex} (hp : Induced p) (r : Nat)
    (f : Face) (hf : Valid f) (hr : f.length + r = 5) :
    vertices p f ≤ 8 * 2 ^ r := by
  induction r generalizing f with
  | zero =>
    simpa using h4 p hp f hf (by omega)
  | succ r ih =>
    obtain ⟨i, hi⟩ := fresh (f := f) (by omega)
    have h (b : Bool) := ih ((i,b) :: f) (valid_cons.mpr ⟨hi,hf⟩) (by simp; omega)
    rw [vertices_split p f i false, Nat.pow_succ, ← Nat.mul_assoc]
    have h₀ := h false
    have h₁ := h true
    simp only [Bool.not_false]
    omega

def half (k : Nat) : Nat := 8 * 2 ^ (5 - k)

theorem cap (h4 : FourFace) {p : List Vertex} (hp : Induced p) {f : Face}
    (hf : Valid f) (hl : f.length ≤ 5) : vertices p f ≤ half f.length :=
  cap_aux h4 hp (5 - f.length) f hf (by omega)

def deficit (p : List Vertex) (f : Face) : Nat := half f.length - vertices p f

/-- The two smaller-face caps ensure that natural subtraction loses no mass. -/
theorem deficit_split (h4 : FourFace) {p : List Vertex} (hp : Induced p)
    {i : Dir} {b : Bool} {f : Face} (hv : Valid ((i,b) :: f)) (hl : f.length < 5) :
    deficit p f = deficit p ((i,b) :: f) + deficit p ((i,!b) :: f) := by
  have hn : Valid ((i,!b) :: f) := valid_cons.mpr (valid_cons.mp hv)
  have h₀ := cap h4 hp hv (by simp; omega)
  have h₁ := cap h4 hp hn (by simp; omega)
  have twice : half f.length = half (f.length + 1) * 2 := by
    unfold half
    rw [show 5 - f.length = (5 - (f.length + 1)).succ by omega,
      Nat.pow_succ, Nat.mul_assoc]
  simp only [deficit, List.length_cons] at h₀ h₁ ⊢
  rw [vertices_split p f i b, twice]
  omega

theorem deficit_perm {f g : Face} (p : List Vertex) (h : f.Perm g) :
    deficit p f = deficit p g := by
  unfold deficit
  rw [vertices_perm p h, h.length_eq]

theorem deficit_mono (h4 : FourFace) {p : List Vertex} (hp : Induced p)
    (t f : Face) (hv : Valid (t ++ f)) (hl : (t ++ f).length ≤ 5) :
    deficit p (t ++ f) ≤ deficit p f := by
  induction t with
  | nil => exact Nat.le_refl _
  | cons a t ih =>
    obtain ⟨i,b⟩ := a
    rw [List.cons_append] at hv hl ⊢
    rw [List.length_cons] at hl
    have cut := deficit_split h4 hp hv (by omega)
    have le := ih (valid_cons.mp hv).2 (by omega)
    omega

/- Endpoint-corrected incidence counts. -/

def boundary (p : List Vertex) (f : Face) : Nat :=
  total (steps p) fun e => (inside f e.1 != inside f e.2).toNat

def finish : Vertex → List Vertex → Vertex
  | s, [] => s
  | _, v :: t => finish v t

theorem degree_sum (s : Vertex) (t : List Vertex) (f : Face) :
    2 * vertices (s :: t) f =
    2 * edges (s :: t) f + boundary (s :: t) f +
      (inside f s).toNat + (inside f (finish s t)).toNat := by
  unfold vertices edges boundary
  induction t generalizing s with
  | nil =>
    simp only [steps, finish, total_cons, total_nil]
    omega
  | cons v t ih =>
    have point : ∀ a b : Bool,
        a.toNat + b.toNat = 2 * (a && b).toNat + (a != b).toNat := by decide
    have pair := point (inside f s) (inside f v)
    simp only [total_cons, steps, finish] at ih ⊢
    specialize ih v
    omega

theorem boundary_layer (p : List Vertex) (i : Dir) (b : Bool) :
    boundary p [(i,b)] = uses p i := by
  unfold boundary uses crossing
  apply total_ext
  intro e _
  cases h : e.1 i <;> cases h' : e.2 i <;> cases b <;> simp [inside, h, h']

/-- An edge cannot change two distinct coordinates. -/
theorem no_double_flip {u v : Vertex} (h : Adj u v) {i j : Dir} (hij : i ≠ j) :
    u i = v i ∨ u j = v j := by
  obtain ⟨d, _, other⟩ := h
  by_cases hi : i = d
  · exact Or.inr (other j (hi ▸ Ne.symm hij))
  · exact Or.inl (other i hi)

/-- Each edge that changes one of i,j meets exactly one of two opposite cells. -/
theorem opposite_boundary {p : List Vertex} (hp : Induced p)
    {i j : Dir} (hij : i ≠ j) (x y : Bool) :
    boundary p [(i,x),(j,y)] + boundary p [(i,!x),(j,!y)] = uses p i + uses p j := by
  unfold boundary uses crossing
  rw [← total_add, ← total_add]
  apply total_ext
  intro e he
  have fact : ∀ a b c d u v : Bool, a = c ∨ b = d →
      (((a == u) && (b == v)) != ((c == u) && (d == v))).toNat +
      (((a == !u) && (b == !v)) != ((c == !u) && (d == !v))).toNat =
      (a != c).toNat + (b != d).toNat := by decide
  simp only [inside, List.all_cons, List.all_nil, Bool.and_true, Bool.true_and]
  exact fact (e.1 i) (e.1 j) (e.2 i) (e.2 j) x y
    (no_double_flip (steps_adj hp.2 e he) hij)

/- Dense 8-faces, then the seven or more least-used coordinates. -/

theorem cell_bound (h7 : SevenFace) (h4 : FourFace) {p : List Vertex}
    (hp : Induced p) {i j : Dir} {x : Bool} (hji : j ≠ i)
    (hd : 123 ≤ vertices p [(i,x)]) (y : Bool) :
    edges p [(j,y),(i,x)] ≤ 48 := by
  have valid (b : Bool) : Valid [(j,b),(i,x)] := by simp [Valid, hji]
  apply h7 p hp _ (valid y) rfl
  have other : vertices p [(j,!y),(i,x)] ≤ 64 :=
    cap h4 hp (valid (!y)) (by simp)
  rw [vertices_split p [(i,x)] j y] at hd
  omega

theorem layer_bound (h7 : SevenFace) (h4 : FourFace) {p : List Vertex}
    (hp : Induced p) {i : Dir} {x : Bool} (hd : 123 ≤ vertices p [(i,x)]) :
    edges p [(i,x)] ≤ 109 := by
  let f : Face := [(i,x)]
  let n := edges p f - 96
  let extra := fun j : Dir => if j = i then n else 0
  have lower : ∀ j ∈ dirs, n ≤ crossing p f j + extra j := by
    intro j _
    by_cases same : j = i
    · simp [extra, same]
    · have h₀ := cell_bound h7 h4 hp same hd false
      have h₁ := cell_bound h7 h4 hp same hd true
      have split := edges_split p f j false
      simp only [Bool.not_false, f] at split
      simp only [n, f, extra, if_neg same]
      omega
  have h := total_lower lower
  rw [dirs_length, total_add, crossings_total hp, total_one] at h
  unfold n f at h
  omega

theorem layer_size (h7 : SevenFace) (h4 : FourFace) {p : List Vertex}
    (hp : Induced p) {i : Dir} (hu : uses p i ≤ 27) (x : Bool) :
    vertices p [(i,x)] ≤ 123 := by
  cases p with
  | nil => simp [vertices]
  | cons s t =>
    by_cases hd : 123 ≤ vertices (s :: t) [(i,x)]
    · have hb := layer_bound h7 h4 hp hd
      have inc := degree_sum s t [(i,x)]
      rw [boundary_layer] at inc
      have bit : ∀ b : Bool, b.toNat ≤ 1 := by decide
      have first := bit (inside [(i,x)] s)
      have last := bit (inside [(i,x)] (finish s t))
      omega
    · omega

theorem tight_direction (h7 : SevenFace) (h4 : FourFace) {p : List Vertex}
    (hp : Induced p) (hl : p.length = 246) {i : Dir} (hu : uses p i ≤ 27) :
    uses p i = 27 ∧ ∀ x, vertices p [(i,x)] = 123 := by
  have eq (x : Bool) : vertices p [(i,x)] = 123 := by
    have h₀ := layer_size h7 h4 hp hu x
    have h₁ := layer_size h7 h4 hp hu (!x)
    have split := vertices_split p [] i x
    rw [vertices_all, hl] at split
    omega
  refine ⟨?_, eq⟩
  have h₀ := layer_bound h7 h4 hp (Nat.le_of_eq (eq false).symm)
  have h₁ := layer_bound h7 h4 hp (Nat.le_of_eq (eq true).symm)
  have split := edges_split p [] i false
  rw [edges_all, hl, Bool.not_false] at split
  unfold uses at hu ⊢
  omega

def selected (p : List Vertex) : List Dir :=
  dirs.filter fun i => uses p i == 27

theorem selected_nodup (p : List Vertex) : (selected p).Nodup :=
  dirs_nodup.sublist List.filter_sublist

theorem selected_uses {p : List Vertex} {i : Dir} (hi : i ∈ selected p) :
    uses p i = 27 :=
  eq_of_beq (List.mem_filter.mp hi).2

theorem seven_selected (h7 : SevenFace) (h4 : FourFace) {p : List Vertex}
    (hp : Induced p) (hl : p.length = 246) : 7 ≤ (selected p).length := by
  have lower : ∀ i ∈ dirs, 28 ≤ uses p i + (uses p i == 27).toNat := by
    intro i _
    by_cases h : uses p i ≤ 27
    · rw [(tight_direction h7 h4 hp hl h).1]
      decide
    · omega
  have h := total_lower lower
  rw [dirs_length, total_add, uses_total hp, hl,
    total_filter dirs (fun i => uses p i == 27)] at h
  unfold selected
  omega

/- The two endpoints and the four cells of a selected pair. -/

theorem finish_bit {s : Vertex} {t : List Vertex} {i : Dir}
    (hu : uses (s :: t) i = 27) : finish s t i = !s i := by
  have inc := degree_sum s t [(i,s i)]
  rw [boundary_layer, hu] at inc
  have diff : finish s t i ≠ s i := by
    intro same
    simp [inside, same] at inc
    omega
  cases h : s i <;> cases g : finish s t i <;> simp_all

theorem pair_vertices (h7 : SevenFace) (h4 : FourFace)
    {s : Vertex} {t : List Vertex} (hp : Induced (s :: t)) (hl : (s :: t).length = 246)
    {i j : Dir} (hij : i ≠ j) (hi : uses (s :: t) i = 27) (hj : uses (s :: t) j = 27) :
    vertices (s :: t) [(i,s i),(j,s j)] = 62 ∧
    vertices (s :: t) [(i,s i),(j,!s j)] = 61 ∧
    vertices (s :: t) [(i,!s i),(j,s j)] = 61 ∧
    vertices (s :: t) [(i,!s i),(j,!s j)] = 62 := by
  have vi := (tight_direction h7 h4 hp hl (Nat.le_of_eq hi)).2
  have vj := (tight_direction h7 h4 hp hl (Nat.le_of_eq hj)).2
  have row : vertices (s :: t) [(i,s i),(j,s j)] +
      vertices (s :: t) [(i,s i),(j,!s j)] = 123 := by
    rw [vertices_perm _ (List.Perm.swap (j,s j) (i,s i) []),
      vertices_perm _ (List.Perm.swap (j,!s j) (i,s i) []), ← vertices_split, vi]
  have col (y : Bool) : vertices (s :: t) [(i,s i),(j,y)] +
      vertices (s :: t) [(i,!s i),(j,y)] = 123 := by
    rw [← vertices_split, vj]
  have col₀ := col (s j)
  have col₁ := col (!s j)
  have bound (x y : Bool) :=
    cell_bound h7 h4 hp hij (Nat.le_of_eq (vj y).symm) x
  have b₀₀ := bound (s i) (s j)
  have b₀₁ := bound (s i) (!s j)
  have b₁₀ := bound (!s i) (s j)
  have b₁₁ := bound (!s i) (!s j)
  have diag := opposite_boundary hp hij (s i) (s j)
  have other := opposite_boundary hp hij (s i) (!s j)
  rw [Bool.not_not] at other
  have d₀₀ := degree_sum s t [(i,s i),(j,s j)]
  have d₀₁ := degree_sum s t [(i,s i),(j,!s j)]
  have d₁₀ := degree_sum s t [(i,!s i),(j,s j)]
  have d₁₁ := degree_sum s t [(i,!s i),(j,!s j)]
  simp [inside, finish_bit hi, finish_bit hj] at d₀₀ d₀₁ d₁₀ d₁₁
  refine ⟨?_, ?_, ?_, ?_⟩ <;> omega

/-- A value relative to the first endpoint, encoded as a literal face assignment. -/
def pin (s : Vertex) (i : Dir) (x : Bool) : Dir × Bool := (i, s i != x)

theorem pair_deficit (h7 : SevenFace) (h4 : FourFace)
    {s : Vertex} {t : List Vertex} (hp : Induced (s :: t)) (hl : (s :: t).length = 246)
    {i j : Dir} (hij : i ≠ j) (hi : i ∈ selected (s :: t)) (hj : j ∈ selected (s :: t))
    (x y : Bool) :
    deficit (s :: t) [pin s i x, pin s j y] = if x = y then 2 else 3 := by
  obtain ⟨a,b,c,d⟩ := pair_vertices h7 h4 hp hl hij (selected_uses hi) (selected_uses hj)
  cases x <;> cases y <;> simp [deficit, half, pin, a, b, c, d]

/- Splitting at an arbitrary position keeps the coordinate order readable. -/

theorem split_at (h4 : FourFace) {p : List Vertex} (hp : Induced p)
    (s : Vertex) (i : Dir) (x : Bool) (u v : Face)
    (hv : Valid (u ++ pin s i x :: v)) (hl : (u ++ pin s i x :: v).length ≤ 5) :
    deficit p (u ++ v) =
      deficit p (u ++ pin s i x :: v) + deficit p (u ++ pin s i (!x) :: v) := by
  have perm (b : Bool) : (pin s i b :: (u ++ v)).Perm (u ++ pin s i b :: v) :=
    List.perm_cons_append_cons _ (List.Perm.refl _)
  have front : Valid (pin s i x :: (u ++ v)) :=
    ((perm x).map Prod.fst).nodup_iff.mpr hv
  have len : (u ++ v).length < 5 := by
    simp only [List.length_append, List.length_cons] at hl ⊢
    omega
  rw [← deficit_perm p (perm x), ← deficit_perm p (perm (!x))]
  unfold pin at front ⊢
  rw [Bool.bne_not]
  exact deficit_split h4 hp front len

/-- A zero in a marginal forces every refinement onto the complementary bit. -/
theorem force_next (h4 : FourFace) {p : List Vertex} (hp : Induced p)
    (s : Vertex) (i : Dir) (x : Bool) (u v : Face)
    (hv : Valid (u ++ pin s i x :: v)) (hl : (u ++ pin s i x :: v).length ≤ 5)
    (hz : deficit p (pin s i x :: v) = 0) :
    deficit p (u ++ pin s i (!x) :: v) = deficit p (u ++ v) := by
  have split := split_at h4 hp s i x u v hv hl
  have le := deficit_mono h4 hp u (pin s i x :: v) hv hl
  omega

/-- Follow 000, 100, 110, 111. The three consecutive sums are 2, 3, 2. -/
theorem triple_deficit (h7 : SevenFace) (h4 : FourFace)
    {s : Vertex} {t : List Vertex} (hp : Induced (s :: t)) (hl : (s :: t).length = 246)
    {a b c : Dir} (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c)
    (ha : a ∈ selected (s :: t)) (hb : b ∈ selected (s :: t))
    (hc : c ∈ selected (s :: t)) :
    deficit (s :: t) [pin s a false, pin s b false, pin s c false] +
    deficit (s :: t) [pin s a true, pin s b true, pin s c true] = 1 := by
  have first := split_at h4 hp s a false [] [pin s b false, pin s c false]
    (by simp [Valid, pin, hab, hac, hbc]) (by simp)
  have second := split_at h4 hp s b false [pin s a true] [pin s c false]
    (by simp [Valid, pin, hab, hac, hbc]) (by simp)
  have third := split_at h4 hp s c false [pin s a true, pin s b true] []
    (by simp [Valid, pin, hab, hac, hbc]) (by simp)
  simp [pair_deficit h7 h4 hp hl hbc hb hc] at first
  simp [pair_deficit h7 h4 hp hl hac ha hc] at second
  simp [pair_deficit h7 h4 hp hl hab ha hb] at third
  omega

theorem three_distinct {a b c : Dir} (h : [a,b,c].Nodup) :
    a ≠ b ∧ a ≠ c ∧ b ≠ c := by
  simpa [not_or, and_assoc] using h

/-- No three extensions of a fixed pair can share the same missing constant. -/
theorem five_obstruction (h7 : SevenFace) (h4 : FourFace)
    {s : Vertex} {t : List Vertex} (hp : Induced (s :: t)) (hl : (s :: t).length = 246)
    {a b c d e : Dir} (hs : [a,b,c,d,e].Sublist (selected (s :: t))) (x : Bool)
    (zc : deficit (s :: t) [pin s c x, pin s a x, pin s b x] = 0)
    (zd : deficit (s :: t) [pin s d x, pin s a x, pin s b x] = 0)
    (ze : deficit (s :: t) [pin s e x, pin s a x, pin s b x] = 0) : False := by
  have hn := hs.nodup (selected_nodup _)
  have hab : a ≠ b := fun he => (List.nodup_cons.mp hn).1 (by simp [he])
  have hs₃ : [c,d,e].Nodup := (List.nodup_cons.mp (List.nodup_cons.mp hn).2).2
  obtain ⟨hcd,hce,hde⟩ := three_distinct hs₃
  have pair := pair_deficit h7 h4 hp hl hab (hs.subset (by simp)) (hs.subset (by simp)) x x
  have triple := triple_deficit h7 h4 hp hl hcd hce hde
    (hs.subset (by simp)) (hs.subset (by simp)) (hs.subset (by simp))
  let A := [pin s a x, pin s b x]
  let C := [pin s c (!x), pin s d (!x), pin s e (!x)]
  have rev : [c,d,e,a,b].Nodup :=
    (List.perm_append_comm (l₁ := [a,b]) (l₂ := [c,d,e])).nodup_iff.mp hn
  have vc : [c,a,b].Nodup :=
    rev.sublist (List.Sublist.cons₂ c (.cons d (.cons e (.refl _))))
  have vd : [c,d,a,b].Nodup :=
    rev.sublist (List.Sublist.cons₂ c (.cons₂ d (.cons e (.refl _))))
  have fc := force_next h4 hp s c x [] A vc (by simp [A]) zc
  have fd := force_next h4 hp s d x [pin s c (!x)] A vd (by simp [A]) zd
  have fe := force_next h4 hp s e x [pin s c (!x), pin s d (!x)] A rev (by simp [A]) ze
  have upper : deficit (s :: t) C ≤ 1 := by
    unfold C
    cases x <;> simp only [Bool.not_false, Bool.not_true] <;> omega
  have le := deficit_mono h4 hp A C hn (by simp [A,C])
  rw [deficit_perm _ (List.perm_append_comm (l₁ := A) (l₂ := C))] at le
  simp only [A, C, List.cons_append, List.nil_append, if_true] at fc fd fe le upper pair
  omega

/- A binary pigeonhole argument on the remaining five or more directions. -/

theorem head_three {xs : List Dir} (h : 3 ≤ xs.length) :
    ∃ a b c, [a,b,c].Sublist xs := by
  match xs with
  | [] | [_] | [_,_] => simp at h
  | a :: b :: c :: tail =>
    refine ⟨a,b,c,.cons₂ a (.cons₂ b (.cons₂ c ?_))⟩
    exact List.nil_sublist _

theorem three_of_five (color : Dir → Bool) (xs : List Dir) (h : 5 ≤ xs.length) :
    ∃ x c d e, [c,d,e].Sublist xs ∧ color c = x ∧ color d = x ∧ color e = x := by
  have sum : (xs.filter color).length + (xs.filter fun i => !color i).length =
      xs.length := by
    clear h
    induction xs with
    | nil => rfl
    | cons i xs ih =>
      rw [List.filter_cons, List.filter_cons]
      cases color i <;> simp <;> omega
  have ex : ∃ x : Bool, 3 ≤ (xs.filter fun i => color i == x).length := by
    by_cases yes : 3 ≤ (xs.filter color).length
    · exact ⟨true, by simpa using yes⟩
    · refine ⟨false, ?_⟩
      simp
      omega
  obtain ⟨x, hx⟩ := ex
  obtain ⟨c,d,e,sub⟩ := head_three hx
  have same (i : Dir) (hi : i ∈ [c,d,e]) : color i = x :=
    eq_of_beq (List.mem_filter.mp (sub.subset hi)).2
  exact ⟨x, c, d, e, sub.trans List.filter_sublist,
    same _ (by simp), same _ (by simp), same _ (by simp)⟩

theorem first_two {xs : List Dir} (h : 7 ≤ xs.length) :
    ∃ a b tail, xs = a :: b :: tail ∧ 5 ≤ tail.length := by
  match xs with
  | [] | [_] => simp at h
  | a :: b :: tail =>
    refine ⟨a,b,tail,rfl,?_⟩
    simp at h
    omega

theorem impossible_246 (h7 : SevenFace) (h4 : FourFace) {p : List Vertex}
    (hp : Induced p) (hl : p.length = 246) : False := by
  cases p with
  | nil => contradiction
  | cons s t =>
    obtain ⟨a,b,ks,sel,len⟩ := first_two (seven_selected h7 h4 hp hl)
    have hn := selected_nodup (s :: t)
    rw [sel, List.nodup_cons, List.nodup_cons, List.mem_cons, not_or] at hn
    have ha : a ∈ selected (s :: t) := by simp [sel]
    have hb : b ∈ selected (s :: t) := by simp [sel]
    let mass := fun (k : Dir) (x : Bool) =>
      deficit (s :: t) [pin s k x, pin s a x, pin s b x]
    let color := fun k => if mass k false = 0 then false else true
    have missing (k : Dir) (hk : k ∈ ks) : mass k (color k) = 0 := by
      have hka : k ≠ a := fun he => hn.1.2 (he ▸ hk)
      have hkb : k ≠ b := fun he => hn.2.1 (he ▸ hk)
      have sum : mass k false + mass k true = 1 :=
        triple_deficit h7 h4 hp hl hka hkb hn.1.1 (by simp [sel, hk]) ha hb
      unfold color
      split <;> omega
    obtain ⟨x,c,d,e,sub,hc,hd,he⟩ := three_of_five color ks len
    have hs : [a,b,c,d,e].Sublist (selected (s :: t)) := by
      rw [sel]
      exact .cons₂ a (.cons₂ b sub)
    have zc := missing c (sub.subset (by simp))
    have zd := missing d (sub.subset (by simp))
    have ze := missing e (sub.subset (by simp))
    rw [hc] at zc
    rw [hd] at zd
    rw [he] at ze
    exact five_obstruction h7 h4 hp hl hs x zc zd ze

/-- Every induced path has at most 244 edges, under just the two local bounds. -/
theorem edge_ceiling (h7 : SevenFace) (h4 : FourFace)
    (p : List Vertex) (hp : Induced p) : p.length - 1 ≤ 244 := by
  by_cases h : p.length - 1 ≤ 244
  · exact h
  · have len : (p.take 246).length = 246 := by
      rw [List.length_take]
      omega
    exact (impossible_246 h7 h4 (hp.take 246) len).elim

end Cube244
