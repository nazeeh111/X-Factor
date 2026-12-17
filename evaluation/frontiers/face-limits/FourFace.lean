import Cube244

/-!
An elementary proof of the four-face cap for induced paths. The two
possibilities are an independent intersection or an edge incident to a
degree-one vertex in the intersection. Both admit at most eight vertices.
-/

namespace Cube244.LocalFour

local instance vertexEq : DecidableEq Vertex := fun u v =>
  decidable_of_iff (∀ i, u i = v i) funext_iff.symm

/- The combinatorics of an ordered induced path. -/

theorem no_loop (x : Vertex) : ¬ Adj x x := by
  rintro ⟨_, h, _⟩
  exact h rfl

theorem reverse_adj {x y : Vertex} (h : Adj x y) : Adj y x := by
  obtain ⟨d, flip, same⟩ := h
  exact ⟨d, Ne.symm flip, fun i hi => (same i hi).symm⟩

theorem first_neighbor {x : Vertex} {t : List Vertex} (h : Chordless (x :: t)) :
    ∃ a, ∀ y ∈ x :: t, Adj x y → y = a := by
  cases t with
  | nil =>
    refine ⟨x, ?_⟩
    intro y hy _
    exact List.mem_singleton.mp hy
  | cons z r =>
    rw [Chordless] at h
    refine ⟨z, ?_⟩
    intro y hy ha
    simp only [List.mem_cons] at hy
    rcases hy with rfl | rfl | hy
    · exact (no_loop _ ha).elim
    · rfl
    · exact (h.2.1 _ hy ha).elim

theorem at_most_two {p : List Vertex} (h : Chordless p) {x : Vertex} (hx : x ∈ p) :
    ∃ a b, ∀ y ∈ p, Adj x y → y = a ∨ y = b := by
  match p with
  | [] => contradiction
  | [u] =>
    exact ⟨u,u,fun _ hy _ => Or.inl (List.mem_singleton.mp hy)⟩
  | u :: v :: r =>
    simp only [List.mem_cons] at hx
    rcases hx with rfl | rfl | hx
    · obtain ⟨a, ha⟩ := first_neighbor h
      exact ⟨a,a,fun y hy hxy => Or.inl (ha y hy hxy)⟩
    · rw [Chordless] at h
      obtain ⟨b, hb⟩ := first_neighbor h.2.2
      refine ⟨u,b,?_⟩
      intro y hy hxy
      exact (List.mem_cons.mp hy).imp_right fun hy' => hb y hy' hxy
    · rw [Chordless] at h
      obtain ⟨a,b,adj⟩ := at_most_two h.2.2 (List.mem_cons_of_mem v hx)
      refine ⟨a,b,?_⟩
      intro y hy hxy
      rcases List.mem_cons.mp hy with rfl | hy
      · exact (h.2.1 x hx (reverse_adj hxy)).elim
      · exact adj y hy hxy

def Independent (p : List Vertex) (f : Face) : Prop :=
  ∀ x ∈ p, ∀ y ∈ p, inside f x = true → inside f y = true → ¬ Adj x y

def Endpoint (p : List Vertex) (f : Face) (x y : Vertex) : Prop :=
  x ∈ p ∧ y ∈ p ∧ inside f x = true ∧ inside f y = true ∧ Adj x y ∧
  ∀ z ∈ p, inside f z = true → Adj x z → z = y

theorem add_isolated {p : List Vertex} {f : Face} {u : Vertex}
    (iso : ∀ z ∈ u :: p, inside f u = true → inside f z = true → ¬ Adj u z)
    (ih : Independent p f ∨ ∃ x y, Endpoint p f x y) :
    Independent (u :: p) f ∨ ∃ x y, Endpoint (u :: p) f x y := by
  rcases ih with indep | ⟨x,y,hx,hy,fx,fy,adj,only⟩
  · left
    intro x hx y hy fx fy ha
    rcases List.mem_cons.mp hx with rfl | hxrest
    · exact iso y hy fx fy ha
    rcases List.mem_cons.mp hy with rfl | hy
    · exact iso x (List.mem_cons_of_mem _ hxrest) fy fx (reverse_adj ha)
    · exact indep x hxrest y hy fx fy ha
  · right
    refine ⟨x,y,List.mem_cons_of_mem _ hx,List.mem_cons_of_mem _ hy,fx,fy,adj,?_⟩
    intro z hz fz ha
    rcases List.mem_cons.mp hz with rfl | hz
    · exact (iso x (List.mem_cons_of_mem _ hx) fz fx (reverse_adj ha)).elim
    · exact only z hz fz ha

/-- Skip isolated vertices until reaching the first edge of the restriction. -/
theorem dichotomy {p : List Vertex} (h : Chordless p) (f : Face) :
    Independent p f ∨ ∃ x y, Endpoint p f x y := by
  induction p with
  | nil => left; simp [Independent]
  | cons u t ih =>
    cases t with
    | nil =>
      left
      intro x hx y hy _ _
      rw [List.mem_singleton] at hx hy
      subst x y
      exact no_loop _
    | cons v r =>
      have hn := h
      rw [Chordless] at hn
      by_cases both : inside f u = true ∧ inside f v = true
      · right
        obtain ⟨a,only⟩ := first_neighbor h
        refine ⟨u,v,by simp,by simp,both.1,both.2,hn.1,?_⟩
        intro z hz _ ha
        exact (only z hz ha).trans (only v (by simp) hn.1).symm
      · apply add_isolated _ (ih hn.2.2)
        intro z hz fu fz ha
        simp only [List.mem_cons] at hz
        rcases hz with rfl | rfl | hz
        · exact no_loop _ ha
        · exact both ⟨fu,fz⟩
        · exact hn.2.1 _ hz ha

/- Incidence counts shared by coordinate selection and face coverage. -/

def seen {α : Type} [DecidableEq α] (xs : List α) (x : α) : Nat :=
  if x ∈ xs then 1 else 0

theorem seen_le {α : Type} [DecidableEq α] (xs : List α) (x : α) : seen xs x ≤ 1 := by
  unfold seen
  split <;> decide

theorem seen_one {α : Type} [DecidableEq α] {xs : List α} {x : α} :
    seen xs x = 1 ↔ x ∈ xs := by simp [seen]

theorem seen_sum {α : Type} [DecidableEq α] {xs : List α} (hn : xs.Nodup) (x : α) :
    total xs (fun y => if x = y then 1 else 0) = seen xs x := by
  induction xs with
  | nil => simp [seen]
  | cons y xs ih =>
    rw [List.nodup_cons] at hn
    rw [total_cons, ih hn.2]
    by_cases h : x = y
    · subst y
      simp [seen, hn.1]
    · simp [seen, h]

theorem total_le {α : Type} {xs : List α} {f g : α → Nat}
    (h : ∀ x ∈ xs, f x ≤ g x) : total xs f ≤ total xs g := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x xs ih =>
    rw [List.forall_mem_cons] at h
    rw [total_cons, total_cons]
    exact Nat.add_le_add h.1 (ih h.2)

theorem hit {α : Type} [DecidableEq α] {x : α} {ys : List α} (hx : x ∈ ys) :
    1 ≤ total ys (fun y => if y = x then 1 else 0) := by
  induction ys with
  | nil => contradiction
  | cons y ys ih =>
    rw [total_cons]
    by_cases eq : y = x
    · simp [eq]
    · rw [if_neg eq, Nat.zero_add]
      exact ih ((List.mem_cons.mp hx).resolve_left (Ne.symm eq))

theorem cover {p : List Vertex} (hp : Induced p) (f : Face) (xs : List Vertex)
    (covers : ∀ v ∈ p, inside f v = true → v ∈ xs) :
    vertices p f ≤ total xs (seen p) := by
  have sum : total xs (seen p) = total p (fun v => total xs (fun w => if w = v then 1 else 0)) := by
    rw [total_swap]
    exact total_ext fun w _ => (seen_sum hp.1 w).symm
  rw [sum]
  apply total_le
  intro v hv
  cases h : inside f v with
  | false => exact Nat.zero_le _
  | true => exact hit (covers v hv h)

def unused (xs : List Dir) : List Dir := dirs.filter fun i => decide (i ∉ xs)

theorem unused_mem {xs : List Dir} {i : Dir} : i ∈ unused xs ↔ i ∉ xs := by
  simp [unused, dirs_full]

theorem unused_length {xs : List Dir} (hn : xs.Nodup) :
    (unused xs).length + xs.length = 9 := by
  have count : total dirs (seen xs) = xs.length := by
    calc
      _ = total dirs (fun i => total xs (fun j => if i = j then 1 else 0)) :=
        total_ext fun i _ => (seen_sum hn i).symm
      _ = xs.length := by rw [total_swap]; simp [total_one]
  unfold unused
  rw [← total_filter, ← count, ← total_add]
  have nine : total dirs (fun _ => 1) = 9 := by simp [dirs_length]
  refine Eq.trans ?_ nine
  apply total_ext
  intro i _
  by_cases h : i ∈ xs <;> simp [seen, h]

theorem some_free {f : Face} (hv : Valid f) (hl : f.length = 5) :
    ∃ i, i ∉ f.map Prod.fst := by
  have h := unused_length hv
  rw [List.length_map, hl] at h
  match eq : unused (f.map Prod.fst) with
  | [] => rw [eq] at h; contradiction
  | i :: _ => exact ⟨i, unused_mem.mp (by rw [eq]; simp)⟩

structure Frame (f : Face) where
  i : Dir
  j : Dir
  k : Dir
  l : Dir
  ij : i ≠ j
  ik : i ≠ k
  il : i ≠ l
  jk : j ≠ k
  jl : j ≠ l
  kl : k ≠ l
  fi : i ∉ f.map Prod.fst
  fj : j ∉ f.map Prod.fst
  fk : k ∉ f.map Prod.fst
  fl : l ∉ f.map Prod.fst
  full : ∀ d, d = i ∨ d = j ∨ d = k ∨ d = l ∨ d ∈ f.map Prod.fst

theorem fill_frame {f : Face} (hv : Valid f) (hl : f.length = 5) {i : Dir}
    (hi : i ∉ f.map Prod.fst) : ∃ F : Frame f, F.i = i := by
  let xs := i :: f.map Prod.fst
  have len : (unused xs).length = 3 := by
    have h := unused_length (List.nodup_cons.mpr ⟨hi,hv⟩)
    rw [List.length_cons, List.length_map, hl] at h
    unfold xs
    omega
  have three {ys : List Dir} (h : ys.length = 3) : ∃ j k l, ys = [j,k,l] := by
    match ys with
    | [] | [_] | [_,_] => simp at h
    | j :: k :: l :: [] => exact ⟨j,k,l,rfl⟩
    | j :: k :: l :: _ :: t => simp at h
  obtain ⟨j,k,l,eq⟩ := three len
  have nd : (unused xs).Nodup := dirs_nodup.sublist List.filter_sublist
  rw [eq] at nd
  obtain ⟨jk,jl,kl⟩ := three_distinct nd
  have mem (d : Dir) : d ∈ [j,k,l] ↔ d ≠ i ∧ d ∉ f.map Prod.fst := by
    rw [← eq, unused_mem]
    simp [xs, not_or]
  obtain ⟨ji,fj⟩ := (mem j).mp (by simp)
  obtain ⟨ki,fk⟩ := (mem k).mp (by simp)
  obtain ⟨li,fl⟩ := (mem l).mp (by simp)
  refine ⟨⟨i,j,k,l,Ne.symm ji,Ne.symm ki,Ne.symm li,jk,jl,kl,hi,fj,fk,fl,?_⟩, rfl⟩
  intro d
  by_cases di : d = i
  · exact Or.inl di
  by_cases df : d ∈ f.map Prod.fst
  · exact Or.inr (Or.inr (Or.inr (Or.inr df)))
  have := (mem d).mpr ⟨di,df⟩
  simp only [List.mem_cons, List.not_mem_nil, or_false] at this
  exact Or.inr (this.imp_right (fun h => h.imp_right Or.inl))

/- Label a coordinate 4-face from any base vertex and ordered free axes. -/

structure Corner where
  a : Bool
  b : Bool
  c : Bool
  d : Bool
  deriving DecidableEq

abbrev O : Corner := ⟨false,false,false,false⟩
abbrev A : Corner := ⟨true, false,false,false⟩
abbrev X₁ : Corner := ⟨false,true, false,false⟩
abbrev X₂ : Corner := ⟨false,false,true, false⟩
abbrev X₃ : Corner := ⟨false,false,false,true ⟩
abbrev B₁ : Corner := ⟨true, true, false,false⟩
abbrev B₂ : Corner := ⟨true, false,true, false⟩
abbrev B₃ : Corner := ⟨true, false,false,true ⟩
abbrev C₁ : Corner := ⟨false,false,true, true ⟩
abbrev C₂ : Corner := ⟨false,true, false,true ⟩
abbrev C₃ : Corner := ⟨false,true, true, false⟩
abbrev D₁ : Corner := ⟨true, false,true, true ⟩
abbrev D₂ : Corner := ⟨true, true, false,true ⟩
abbrev D₃ : Corner := ⟨true, true, true, false⟩
abbrev T : Corner := ⟨false,true,true,true⟩
abbrev U : Corner := ⟨true, true,true,true⟩

def cube : List Corner := [O,A, X₁,B₁, X₂,B₂, X₃,B₃, C₁,D₁, C₂,D₂, C₃,D₃, T,U]

theorem cube_full (x : Corner) : x ∈ cube := by
  obtain ⟨a,b,c,d⟩ := x
  cases a <;> cases b <;> cases c <;> cases d <;> decide

abbrev Near (x y : Corner) : Prop :=
  (x.a ≠ y.a ∧ x.b = y.b ∧ x.c = y.c ∧ x.d = y.d) ∨
  (x.a = y.a ∧ x.b ≠ y.b ∧ x.c = y.c ∧ x.d = y.d) ∨
  (x.a = y.a ∧ x.b = y.b ∧ x.c ≠ y.c ∧ x.d = y.d) ∨
  (x.a = y.a ∧ x.b = y.b ∧ x.c = y.c ∧ x.d ≠ y.d)

theorem agree_fixed {f : Face} {x y : Vertex} (hx : inside f x = true)
    (hy : inside f y = true) {d : Dir} (hd : d ∈ f.map Prod.fst) : x d = y d := by
  obtain ⟨z,hz,rfl⟩ := List.mem_map.mp hd
  unfold inside at hx hy
  rw [List.all_eq_true] at hx hy
  exact (eq_of_beq (hx z hz)).trans (eq_of_beq (hy z hz)).symm

namespace Frame
variable {f : Face} (F : Frame f) (s : Vertex)

def point (x : Corner) : Vertex := fun d =>
  if d = F.i then s d != x.a
  else if d = F.j then s d != x.b
  else if d = F.k then s d != x.c
  else if d = F.l then s d != x.d
  else s d

def project (v : Vertex) : Corner :=
  ⟨s F.i != v F.i, s F.j != v F.j, s F.k != v F.k, s F.l != v F.l⟩

@[simp] theorem point_i (x : Corner) : F.point s x F.i = (s F.i != x.a) := by simp [point]

@[simp] theorem point_j (x : Corner) : F.point s x F.j = (s F.j != x.b) := by
  simp [point, Ne.symm F.ij]

@[simp] theorem point_k (x : Corner) : F.point s x F.k = (s F.k != x.c) := by
  simp [point, Ne.symm F.ik, Ne.symm F.jk]

@[simp] theorem point_l (x : Corner) : F.point s x F.l = (s F.l != x.d) := by
  simp [point, Ne.symm F.il, Ne.symm F.jl, Ne.symm F.kl]

theorem point_fixed (x : Corner) {d : Dir} (hd : d ∈ f.map Prod.fst) :
    F.point s x d = s d := by
  have di : d ≠ F.i := fun e => F.fi (e ▸ hd)
  have dj : d ≠ F.j := fun e => F.fj (e ▸ hd)
  have dk : d ≠ F.k := fun e => F.fk (e ▸ hd)
  have dl : d ≠ F.l := fun e => F.fl (e ▸ hd)
  simp [point, di, dj, dk, dl]

theorem in_face (hs : inside f s = true) (x : Corner) : inside f (F.point s x) = true := by
  unfold inside at hs ⊢
  rw [List.all_eq_true] at hs ⊢
  intro z hz
  rw [F.point_fixed s x (List.mem_map.mpr ⟨z,hz,rfl⟩)]
  exact hs z hz

theorem project_point (x : Corner) : F.project s (F.point s x) = x := by
  have invol : ∀ a b : Bool, (a != (a != b)) = b := by decide
  simp [project, invol]

theorem distinct {x y : Corner} (h : x ≠ y) : F.point s x ≠ F.point s y := by
  intro eq
  have := congrArg (F.project s) eq
  rw [F.project_point, F.project_point] at this
  exact h this

theorem point_project (hs : inside f s = true) {v : Vertex} (hv : inside f v = true) :
    F.point s (F.project s v) = v := by
  have invol : ∀ a b : Bool, (a != (a != b)) = b := by decide
  funext d
  rcases F.full d with rfl | rfl | rfl | rfl | hd
  · rw [point_i]; exact invol _ _
  · rw [point_j]; exact invol _ _
  · rw [point_k]; exact invol _ _
  · rw [point_l]; exact invol _ _
  · exact (F.point_fixed s _ hd).trans (agree_fixed hs hv hd)

theorem adjacent {x y : Corner} (h : Near x y) : Adj (F.point s x) (F.point s y) := by
  have diff : ∀ a b c : Bool, b ≠ c → (a != b) ≠ (a != c) := by decide
  rcases h with ⟨a,b,c,d⟩ | ⟨a,b,c,d⟩ | ⟨a,b,c,d⟩ | ⟨a,b,c,d⟩
  · refine ⟨F.i, ?_, ?_⟩
    · rw [point_i,point_i]; exact diff _ _ _ a
    · intro r hr; simp [point, hr, b, c, d]
  · refine ⟨F.j, ?_, ?_⟩
    · rw [point_j,point_j]; exact diff _ _ _ b
    · intro r hr; simp [point, hr, a, c, d]
  · refine ⟨F.k, ?_, ?_⟩
    · rw [point_k,point_k]; exact diff _ _ _ c
    · intro r hr; simp [point, hr, a, b, d]
  · refine ⟨F.l, ?_, ?_⟩
    · rw [point_l,point_l]; exact diff _ _ _ d
    · intro r hr; simp [point, hr, a, b, c]

theorem origin : F.point s O = s := by
  funext d
  simp [point,O]

theorem first {v : Vertex} (flip : s F.i ≠ v F.i)
    (same : ∀ d, d ≠ F.i → s d = v d) : F.point s A = v := by
  have invert : ∀ a b : Bool, a ≠ b → (a != true) = b := by decide
  funext d
  by_cases h : d = F.i
  · subst d; rw [point_i]; exact invert _ _ flip
  · simp [point,A,h,same d h]

def weight (p : List Vertex) (x : Corner) : Nat := seen p (F.point s x)

theorem bit (p : List Vertex) (x : Corner) : F.weight s p x ≤ 1 := seen_le _ _

theorem bounds {p : List Vertex} (hp : Induced p) (hs : inside f s = true) :
    vertices p f ≤ total cube (F.weight s p) := by
  have h := cover hp f (cube.map (F.point s)) fun v _ hv =>
    List.mem_map.mpr ⟨F.project s v, cube_full _, F.point_project s hs hv⟩
  simpa only [weight, total, List.map_map, Function.comp_def] using h

end Frame

/- Transport the path degree bound to the occupancy of four named neighbors. -/

theorem three_neighbors {p : List Vertex} (hp : Induced p) {x y z w : Vertex}
    (hy : Adj x y) (hz : Adj x z) (hw : Adj x w)
    (yz : y ≠ z) (yw : y ≠ w) (zw : z ≠ w) (hx : seen p x = 1) :
    seen p y + seen p z + seen p w ≤ 2 := by
  obtain ⟨a,b,only⟩ := at_most_two hp.2 (seen_one.mp hx)
  apply Nat.le_of_not_gt
  intro more
  have by' := seen_le p y
  have bz := seen_le p z
  have bw := seen_le p w
  have Y := only y (seen_one.mp (by omega)) hy
  have Z := only z (seen_one.mp (by omega)) hz
  have W := only w (seen_one.mp (by omega)) hw
  rcases Y with h | h <;> rcases Z with g | g <;> rcases W with k | k
  · exact yz (h.trans g.symm)
  · exact yz (h.trans g.symm)
  · exact yw (h.trans k.symm)
  · exact zw (g.trans k.symm)
  · exact zw (g.trans k.symm)
  · exact yw (h.trans k.symm)
  · exact yz (h.trans g.symm)
  · exact yz (h.trans g.symm)

def Around (x a b c d : Corner) : Prop :=
  Near x a ∧ Near x b ∧ Near x c ∧ Near x d ∧ [a,b,c,d].Nodup

local instance near_dec (x y : Corner) : Decidable (Near x y) := by
  unfold Near
  infer_instance

local instance around_dec (x a b c d : Corner) : Decidable (Around x a b c d) := by
  unfold Around
  infer_instance

def Limited (m : Corner → Nat) : Prop :=
  ∀ x a b c d, Around x a b c d → m x = 1 → m a + m b + m c + m d ≤ 2

theorem Frame.limited {f : Face} (F : Frame f) (s : Vertex) {p : List Vertex}
    (hp : Induced p) : Limited (F.weight s p) := by
  rintro x a b c d ⟨ha,hb,hc,hd,hn⟩ hx
  have sep : a ≠ b ∧ a ≠ c ∧ a ≠ d ∧ b ≠ c ∧ b ≠ d ∧ c ≠ d := by
    simpa [not_or, and_assoc] using hn
  obtain ⟨ab,ac,ad,bc,bd,cd⟩ := sep
  have xa := F.adjacent s ha
  have xb := F.adjacent s hb
  have xc := F.adjacent s hc
  have xd := F.adjacent s hd
  have abc := three_neighbors hp xa xb xc
    (F.distinct s ab) (F.distinct s ac) (F.distinct s bc) hx
  have abd := three_neighbors hp xa xb xd
    (F.distinct s ab) (F.distinct s ad) (F.distinct s bd) hx
  have acd := three_neighbors hp xa xc xd
    (F.distinct s ac) (F.distinct s ad) (F.distinct s cd) hx
  have bcd := three_neighbors hp xb xc xd
    (F.distinct s bc) (F.distinct s bd) (F.distinct s cd) hx
  unfold Frame.weight
  omega

theorem independent_bound {f : Face} (F : Frame f) {s : Vertex} (hs : inside f s = true)
    {p : List Vertex} (hi : Independent p f) : total cube (F.weight s p) ≤ 8 := by
  have pair (x y : Corner) (near : Near x y) : F.weight s p x + F.weight s p y ≤ 1 := by
    have bx := F.bit s p x
    have by' := F.bit s p y
    apply Nat.le_of_not_gt
    intro more
    have occx : F.weight s p x = 1 := by omega
    have occy : F.weight s p y = 1 := by omega
    exact hi _ (seen_one.mp occx) _ (seen_one.mp occy)
      (F.in_face s hs x) (F.in_face s hs y) (F.adjacent s near)
  have p₀ := pair O A (by decide)
  have p₁ := pair X₁ B₁ (by decide)
  have p₂ := pair X₂ B₂ (by decide)
  have p₃ := pair X₃ B₃ (by decide)
  have p₄ := pair C₁ D₁ (by decide)
  have p₅ := pair C₂ D₂ (by decide)
  have p₆ := pair C₃ D₃ (by decide)
  have p₇ := pair T U (by decide)
  simp only [cube, total_cons, total_nil]
  omega

/- An endpoint is O and its only occupied neighbor is A. The three X vertices
are absent. Let b,c,d count the occupied B,C,D vertices, and t,u the two tops. -/

theorem corner_arithmetic (b c d t u : Nat)
    (hb : b ≤ 1) (hc : c ≤ 3) (ht : t ≤ 1) (hu : u ≤ 1)
    (bd : b + 2*d ≤ 6) (dc : d + c + 3*u + 2*b ≤ 9)
    (tc : t = 1 → c + u ≤ 2) (ud : u = 1 → d + t ≤ 2) :
    b + c + d + t + u ≤ 6 := by
  by_cases occupiedT : t = 1
  · have := tc occupiedT
    omega
  · by_cases occupiedU : u = 1
    · have := ud occupiedU
      omega
    · omega

theorem endpoint_bound (m : Corner → Nat) (bit : ∀ x, m x ≤ 1) (deg : Limited m)
    (origin : m O = 1) (first : m A = 1)
    (x₁ : m X₁ = 0) (x₂ : m X₂ = 0) (x₃ : m X₃ = 0) : total cube m ≤ 8 := by
  have hb : m B₁ + m B₂ + m B₃ ≤ 1 := by
    have := deg A O B₁ B₂ B₃ (by decide) first
    omega
  have hc : m C₁ + m C₂ + m C₃ ≤ 3 := by
    have := bit C₁
    have := bit C₂
    have := bit C₃
    omega
  -- Every occupied B already sees A, leaving room for at most one adjacent D.
  have B (x y z v : Corner) (near : Around x A y z v) : m x + m y + m z ≤ 2 := by
    have := bit x
    have := bit y
    have := bit z
    by_cases hx : m x = 1
    · have := deg x A y z v near hx
      omega
    · omega
  have b₁ := B B₁ D₂ D₃ X₁ (by decide)
  have b₂ := B B₂ D₁ D₃ X₂ (by decide)
  have b₃ := B B₃ D₁ D₂ X₃ (by decide)
  -- The two B neighbors together count at most one, even when D is absent.
  have D (x y z v : Corner) (near : Around x y U z v) (small : m z + m v ≤ 1) :
      m x + m y + m U + m z + m v ≤ 3 := by
    have := bit x
    have := bit y
    have := bit U
    by_cases hx : m x = 1
    · have := deg x y U z v near hx
      omega
    · omega
  have d₁ := D D₁ C₁ B₂ B₃ (by decide) (by omega)
  have d₂ := D D₂ C₂ B₁ B₃ (by decide) (by omega)
  have d₃ := D D₃ C₃ B₁ B₂ (by decide) (by omega)
  have bound := corner_arithmetic (m B₁ + m B₂ + m B₃) (m C₁ + m C₂ + m C₃)
    (m D₁ + m D₂ + m D₃) (m T) (m U) hb hc (bit T) (bit U) (by omega) (by omega)
    (deg T C₁ C₂ C₃ U (by decide)) (deg U D₁ D₂ D₃ T (by decide))
  simp only [cube, total_cons, total_nil]
  omega

theorem endpoint_face {f : Face} (hv : Valid f) (hl : f.length = 5)
    {p : List Vertex} (hp : Induced p) {s v : Vertex} (he : Endpoint p f s v) :
    vertices p f ≤ 8 := by
  obtain ⟨hs,hv',fs,fv,⟨i,flip,same⟩,only⟩ := he
  have free : i ∉ f.map Prod.fst := fun h => flip (agree_fixed fs fv h)
  obtain ⟨F,hi⟩ := fill_frame hv hl free
  have first : F.point s A = v := by
    apply F.first
    · rw [hi]; exact flip
    · rw [hi]; exact same
  have occO : F.weight s p O = 1 := by
    rw [Frame.weight, F.origin]
    exact seen_one.mpr hs
  have occA : F.weight s p A = 1 := by
    rw [Frame.weight, first]
    exact seen_one.mpr hv'
  have absent (x : Corner) (near : Near O x) (other : x ≠ A) : F.weight s p x = 0 := by
    have none : F.point s x ∉ p := by
      intro mem
      have adj := F.adjacent s near
      rw [F.origin] at adj
      have eq := only _ mem (F.in_face s fs x) adj
      exact F.distinct s other (eq.trans first.symm)
    simp [Frame.weight, seen, none]
  exact Nat.le_trans (F.bounds s hp fs)
    (endpoint_bound _ (F.bit s p) (F.limited s hp) occO occA
      (absent X₁ (by decide) (by decide)) (absent X₂ (by decide) (by decide))
      (absent X₃ (by decide) (by decide)))

end Cube244.LocalFour

namespace Cube244
open LocalFour

/-- The four-face bound follows from the induced path definition alone. -/
theorem four_face : FourFace := by
  intro p hp f hv hl
  rcases dichotomy hp.2 f with indep | ⟨s,v,he⟩
  · match eq : p.filter (inside f) with
    | [] =>
      unfold vertices
      rw [total_filter, eq]
      simp
    | s :: t =>
      have mem : s ∈ p.filter (inside f) := by rw [eq]; simp
      have fs := (List.mem_filter.mp mem).2
      obtain ⟨i,hi⟩ := some_free hv hl
      obtain ⟨F,_⟩ := fill_frame hv hl hi
      exact Nat.le_trans (F.bounds s hp fs) (independent_bound F fs indep)
  · exact endpoint_face hv hl hp he

/-- The only remaining mathematical premise is the 7-face table implication. -/
theorem edge_ceiling_seven (h7 : SevenFace) (p : List Vertex) (hp : Induced p) :
    p.length - 1 ≤ 244 :=
  edge_ceiling h7 four_face p hp

#print axioms Cube244.four_face
#print axioms Cube244.edge_ceiling_seven

end Cube244
