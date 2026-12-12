module

/-! A rectangle-free five-colouring of the 26 by 26 grid.
    Run with lean Colouring26.lean. No Mathlib or external input is needed. -/

public section

namespace Colouring26

private def rows : List (List (Fin 5)) := [
  [3,4,4,1,2,4,1,3,1,4,3,1,0,2,2,1,0,2,4,3,0,0,2,3,0,4],
  [1,3,4,4,3,2,4,1,1,1,4,3,1,0,2,2,3,0,2,4,3,0,0,2,4,0],
  [4,1,3,4,1,3,2,4,3,1,1,4,2,1,0,2,4,3,0,2,2,3,0,0,0,4],
  [4,4,1,3,4,1,3,2,4,3,1,1,2,2,1,0,2,4,3,0,0,2,3,0,4,0],
  [4,1,3,2,0,2,3,3,0,2,4,3,3,2,1,1,0,0,4,2,1,4,4,0,3,1],
  [2,4,1,3,3,0,2,3,3,0,2,4,1,3,2,1,2,0,0,4,0,1,4,4,1,3],
  [3,2,4,1,3,3,0,2,4,3,0,2,1,1,3,2,4,2,0,0,4,0,1,4,3,1],
  [1,3,2,4,2,3,3,0,2,4,3,0,2,1,1,3,0,4,2,0,4,4,0,1,1,3],
  [1,1,2,3,0,1,4,4,4,0,0,2,0,4,2,3,1,3,4,2,3,2,1,3,3,0],
  [3,1,1,2,4,0,1,4,2,4,0,0,3,0,4,2,2,1,3,4,3,3,2,1,0,3],
  [2,3,1,1,4,4,0,1,0,2,4,0,2,3,0,4,4,2,1,3,1,3,3,2,3,0],
  [1,2,3,1,1,4,4,0,0,0,2,4,4,2,3,0,3,4,2,1,2,1,3,3,0,3],
  [0,2,4,3,2,1,1,4,0,1,3,3,0,0,3,4,2,4,0,2,1,3,4,2,1,2],
  [3,0,2,4,4,2,1,1,3,0,1,3,4,0,0,3,2,2,4,0,2,1,3,4,2,1],
  [4,3,0,2,1,4,2,1,3,3,0,1,3,4,0,0,0,2,2,4,4,2,1,3,1,2],
  [2,4,3,0,1,1,4,2,1,3,3,0,0,3,4,0,4,0,2,2,3,4,2,1,2,1],
  [0,2,2,1,0,3,2,0,4,2,1,3,4,3,0,4,1,1,3,4,0,4,2,3,1,4],
  [1,0,2,2,0,0,3,2,3,4,2,1,4,4,3,0,4,1,1,3,3,0,4,2,4,1],
  [2,1,0,2,2,0,0,3,1,3,4,2,0,4,4,3,3,4,1,1,2,3,0,4,1,4],
  [2,2,1,0,3,2,0,0,2,1,3,4,3,0,4,4,1,3,4,1,4,2,3,0,4,1],
  [0,0,4,3,4,3,0,2,2,2,1,4,3,4,2,1,3,0,1,3,2,4,1,1,0,2],
  [3,0,0,4,2,4,3,0,4,2,2,1,1,3,4,2,3,3,0,1,1,2,4,1,2,0],
  [4,3,0,0,0,2,4,3,1,4,2,2,2,1,3,4,1,3,3,0,1,1,2,4,0,2],
  [0,4,3,0,3,0,2,4,2,1,4,2,4,2,1,3,0,1,3,3,4,1,1,2,2,0],
  [2,0,2,0,1,4,1,4,0,3,0,3,1,2,1,2,1,3,1,3,0,4,0,4,4,2],
  [0,2,0,2,4,1,4,1,3,0,3,0,2,1,2,1,3,1,3,1,4,0,4,0,2,4]]

/-- The cell in row `r` and column `c` of Figure 1, indexed from zero. -/
def colour (r c : Fin 26) : Fin 5 :=
  (rows.getD r.val []).getD c.val 0

private def common (r s : Fin 26) (k : Fin 5) : List (Fin 26) :=
  (List.finRange 26).filter fun j => colour r j == k && colour s j == k

set_option maxHeartbeats 20000000 in
private theorem checked :
    ∀ r s : Fin 26, r < s → ∀ k : Fin 5, (common r s k).length ≤ 1 := by
  decide +kernel

private theorem unique {a b : Fin 26} {l : List (Fin 26)}
    (h : l.length ≤ 1) (ha : a ∈ l) (hb : b ∈ l) : a = b := by
  match l with
  | [] => simp at ha
  | [_] => exact (List.eq_of_mem_singleton ha).trans (List.eq_of_mem_singleton hb).symm
  | _ :: _ :: _ => simp at h

/-- Four equal entries at the corners of a rectangle force a repeated row or column. -/
theorem valid (r s a b : Fin 26)
    (h₁ : colour r a = colour r b) (h₂ : colour r a = colour s a)
    (h₃ : colour r a = colour s b) : r = s ∨ a = b := by
  by_cases h : r = s
  · exact Or.inl h
  right
  rcases Fin.lt_or_lt_of_ne h with h | h
  · apply unique (checked r s h (colour r a))
    · simp [common, List.mem_finRange, ← h₂]
    · simp [common, List.mem_finRange, ← h₁, ← h₃]
  · apply unique (checked s r h (colour r a))
    · simp [common, List.mem_finRange, ← h₂]
    · simp [common, List.mem_finRange, ← h₁, ← h₃]

/-- There is a five-colouring of the 26 × 26 grid with no monochromatic rectangle. -/
theorem exists_five_colouring :
    ∃ f : Fin 26 → Fin 26 → Fin 5, ∀ r s a b,
      f r a = f r b → f r a = f s a → f r a = f s b → r = s ∨ a = b :=
  ⟨colour, valid⟩

#print axioms exists_five_colouring

end Colouring26
