/-!
# Erdős Problem #312: kernel-checked finite part of the partial result for 1 < K ≤ 1007/510

Definitions and statements only. No Mathlib. `Solution.lean` proves `Claim` and `ClaimExt`.

For a finite multiset `B` of positive integers write `Σ(B) = ∑ 1/b` and let `f(B)` be the largest
submultiset sum that is at most 1. The written proof in `SUBMISSION_DRAFT.md` shows
`ε(K) = max_B (1 - f(B) - max(0, K - Σ(B)))` once this maximum is at least `1/(R+1)`, where `B` runs
over the multisets on `{2, …, R}` with multiplicity of `a` below `a`, and `R = 16`.

What this file states, and Lean checks:
* `rows` lists five multisets. Each is admissible for `R = 16`, and its `Σ` and `f` are exactly as
  recorded. `f` is checked against **every** submultiset.
* For **every rational** `K = n/d` with `1 < K ≤ 1007/510`, the maximum of the contributions of the
  five rows, together with the empty multiset, equals the piecewise formula of the theorem. That value
  is at least `1/17` (`Claim`). The same holds on `1 < K ≤ 89/45` with `1/18` (`ClaimExt`).

What is NOT stated or checked here:
* That no other admissible multiset contributes more. This is the exhaustive search over 419,133
  multisets (1,040,173 for `R = 17`). It is checked by the Python scripts in `checks/`.
* The reduction from all finite multisets to this finite maximum: padding, cutoff identity and the
  size bound `N₀ = 121`. It is a written proof.
* Real (irrational) `K`. The formula and the contributions are continuous and piecewise linear with
  rational breakpoints, so the rational statement determines them, but that step is not formalized.
-/
namespace Erdos312

/-- All submultisets of a list: one sublist for each subset of positions. -/
def subs : List Nat → List (List Nat)
  | [] => [[]]
  | a :: t => subs t ++ (subs t).map (a :: ·)

/-- Common unit `U = 11220 = lcm(4, 3, 5, 11, 17, 30, 132, 510)`. Values are measured in `1/U`. -/
def U : Nat := 11220

/-- `Σ(S)` in units of `1/U`. Exact when every element divides `U` (checked in `Exact`). -/
def rs (S : List Nat) : Nat := (S.map (fun a => U / a)).foldr (· + ·) 0

/-- A multiset `B` with `Σ(B) = sigma / U` and `f(B) = best / U`. -/
structure Row where
  B : List Nat
  sigma : Nat
  best : Nat
deriving DecidableEq

/-- The five undominated rows of the draft's table:
`{2,3,3}`: Σ = 7/6, f = 5/6. `{2,3,3,5}`: 41/30, 13/15. `{2,3,3,5,5}`: 47/30, 9/10.
`{2,3,3,4,11,11}`: 211/132, 41/44. `{2,3,3,5,5,5,5}`: 59/30, 14/15. -/
def rows : List Row :=
  [ ⟨[2, 3, 3], 13090, 9350⟩,
    ⟨[2, 3, 3, 5], 15334, 9724⟩,
    ⟨[2, 3, 3, 5, 5], 17578, 10098⟩,
    ⟨[2, 3, 3, 4, 11, 11], 17935, 10455⟩,
    ⟨[2, 3, 3, 5, 5, 5, 5], 22066, 10472⟩ ]

/-- Admissible for the cutoff `R = 16`: entries in `[2, 16]`, multiplicity of `a` below `a`. -/
def Admissible (B : List Nat) : Prop := ∀ a ∈ B, 2 ≤ a ∧ a ≤ 16 ∧ B.count a < a

/-- `r` records `Σ(B)` and `f(B)` exactly: every denominator is positive and divides `U`; the total is
`sigma`; some submultiset sums to `best ≤ U`; every submultiset with sum `≤ U` sums to at most `best`. -/
def Exact (r : Row) : Prop :=
  (∀ a ∈ r.B, 0 < a ∧ U % a = 0) ∧ rs r.B = r.sigma ∧ r.best ≤ U ∧
  (∃ S ∈ subs r.B, rs S = r.best) ∧ (∀ S ∈ subs r.B, rs S ≤ U → rs S ≤ r.best)

/-- Contribution `g(B) - max(0, K - Σ(B)) = min(g, g + Σ - K)` of a row at `K = n/d`, in units of
`1/(U d)`, where `g = 1 - f`. -/
def contrib (r : Row) (n d : Int) : Int :=
  min ((11220 - (r.best : Int)) * d) ((11220 - (r.best : Int)) * d + (r.sigma : Int) * d - 11220 * n)

/-- Maximum over the five rows and the empty multiset (contribution `1 - K`), in units of `1/(U d)`. -/
def envelope (n d : Int) : Int :=
  rows.foldr (fun r acc => max (contrib r n d) acc) (11220 * d - 11220 * n)

/-- The theorem's piecewise formula at `K = n/d`, in units of `1/(U d)`.
`1870 = U/6`, `14960 = 4U/3`, `1496 = 2U/15`, `16830 = 3U/2`, `1122 = U/10`, `18700 = 5U/3`,
`748 = U/15`, `22814 = 61U/30`. -/
def formula (n d : Int) : Int :=
  if 6 * n ≤ 7 * d then 1870 * d                         -- 1/6       on 1 < K ≤ 7/6
  else if 5 * n ≤ 6 * d then 14960 * d - 11220 * n       -- 4/3 - K   on 7/6 < K ≤ 6/5
  else if 30 * n ≤ 41 * d then 1496 * d                  -- 2/15      on 6/5 < K ≤ 41/30
  else if 5 * n ≤ 7 * d then 16830 * d - 11220 * n       -- 3/2 - K   on 41/30 < K ≤ 7/5
  else if 30 * n ≤ 47 * d then 1122 * d                  -- 1/10      on 7/5 < K ≤ 47/30
  else if 5 * n ≤ 8 * d then 18700 * d - 11220 * n       -- 5/3 - K   on 47/30 < K ≤ 8/5
  else if 30 * n ≤ 59 * d then 748 * d                   -- 1/15      on 8/5 < K ≤ 59/30
  else 22814 * d - 11220 * n                             -- 61/30 - K on 59/30 < K

/-- The kernel-checked finite part on `1 < K ≤ 1007/510`. -/
def Claim : Prop :=
  (∀ r ∈ rows, Admissible r.B ∧ Exact r) ∧
  ∀ n d : Int, 0 < d → d < n → 510 * n ≤ 1007 * d →
    envelope n d = formula n d ∧ 17 * formula n d ≥ 11220 * d

/-- The same envelope identity on the extended range `1 < K ≤ 89/45`, with minimum `1/18`. -/
def ClaimExt : Prop :=
  ∀ n d : Int, 0 < d → d < n → 45 * n ≤ 89 * d →
    envelope n d = formula n d ∧ 18 * formula n d ≥ 11220 * d

/-- The value at the right end `K = 1007/510` is exactly `1/17`, and at `K = 89/45` it is `1/18`. -/
def Endpoints : Prop :=
  17 * formula 1007 510 = 11220 * 510 ∧ 18 * formula 89 45 = 11220 * 45

end Erdos312
