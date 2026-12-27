import Challenge
/-!
Proofs of the statements in `Challenge.lean`. No Mathlib, no `sorry`, no `native_decide`,
no added axioms. Finite facts use `decide +kernel` (plain kernel evaluation); the statements over all
rationals use `omega` after case splits.
-/
namespace Erdos312

theorem rows_ok : ∀ r ∈ rows, Admissible r.B ∧ Exact r := by
  unfold Admissible Exact
  decide +kernel

/-- The envelope as an explicit expression, for `omega`. -/
theorem envelope_eq (n d : Int) : envelope n d =
    max (min (1870 * d) (1870 * d + 13090 * d - 11220 * n))
    (max (min (1496 * d) (1496 * d + 15334 * d - 11220 * n))
    (max (min (1122 * d) (1122 * d + 17578 * d - 11220 * n))
    (max (min (765 * d) (765 * d + 17935 * d - 11220 * n))
    (max (min (748 * d) (748 * d + 22066 * d - 11220 * n))
      (11220 * d - 11220 * n))))) := by
  rfl

theorem envelope_formula (n d : Int) (h0 : 0 < d) (h1 : d < n) (h2 : 45 * n ≤ 89 * d) :
    envelope n d = formula n d ∧ 18 * formula n d ≥ 11220 * d := by
  rw [envelope_eq]
  unfold formula
  repeat' split
  all_goals omega

theorem claim : Claim := by
  refine ⟨rows_ok, fun n d h0 h1 h2 => ?_⟩
  have h2' : 45 * n ≤ 89 * d := by omega
  obtain ⟨he, _⟩ := envelope_formula n d h0 h1 h2'
  refine ⟨he, ?_⟩
  unfold formula
  repeat' split
  all_goals omega

theorem claimExt : ClaimExt := envelope_formula

theorem endpoints : Endpoints := by
  unfold Endpoints formula
  decide

end Erdos312

#print axioms Erdos312.claim
#print axioms Erdos312.claimExt
#print axioms Erdos312.endpoints
