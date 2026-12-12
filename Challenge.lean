module

/-!
# A rectangle-free five-colouring of the 26 × 26 grid

A rectangle is the product of two distinct rows and two distinct columns.
The three equalities below say that all four corners have the same colour.
The conclusion forces one of the two pairs of indices to coincide.
-/

namespace Colouring26

/-- There is a five-colouring of the 26 × 26 grid with no monochromatic rectangle. -/
public theorem exists_five_colouring :
    ∃ f : Fin 26 → Fin 26 → Fin 5, ∀ r s a b,
      f r a = f r b → f r a = f s a → f r a = f s b → r = s ∨ a = b := by
  sorry

end Colouring26
