import Std

namespace Chessboard

abbrev Cell := Nat × Nat
inductive Domino where
  | horizontal (x y : Nat)
  | vertical (x y : Nat)

def cells : List Domino → List Cell
  | [] => []
  | .horizontal x y :: ds => (x, y) :: (x + 1, y) :: cells ds
  | .vertical x y :: ds => (x, y) :: (x, y + 1) :: cells ds

def board (otherDiagonal : Bool) : List Cell :=
  let full := (List.range 8).flatMap fun x => (List.range 8).map fun y => (x,y)
  if otherDiagonal then full.filter (fun c => c != (0,7) && c != (7,0))
  else full.filter (fun c => c != (0,0) && c != (7,7))

def color (c : Cell) : Int := if (c.1 + c.2) % 2 = 0 then 1 else -1

def balance : List Cell → Int
  | [] => 0
  | c :: cs => color c + balance cs

theorem perm_balance {xs ys : List Cell} (h : xs.Perm ys) : balance xs = balance ys := by
  induction h <;> simp_all [balance, Int.add_left_comm, Int.add_assoc, Int.add_comm]

theorem tiled_balance (ds : List Domino) : balance (cells ds) = 0 := by
  induction ds with
  | nil => rfl
  | cons d ds ih =>
    cases d <;> simp only [cells, balance, ih, Int.add_zero, color] <;>
      split <;> split <;> omega

/-- Permutation demands exactly the same cells with the same multiplicities. -/
theorem no_tiling (otherDiagonal : Bool) (ds : List Domino) :
    ¬ (cells ds).Perm (board otherDiagonal) := by
  intro covers
  have nonzero : balance (board otherDiagonal) ≠ 0 := by cases otherDiagonal <;> decide
  exact nonzero ((perm_balance covers).symm.trans (tiled_balance ds))

#print axioms no_tiling
end Chessboard
