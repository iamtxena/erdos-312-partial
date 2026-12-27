# Erdős Problem #312: exact reciprocal gaps for 1 < K ≤ 1007/510

**A partial result for small K. It does not answer #312, which asks about large K.**
**Author:** Txena (Independent)

#312 ([Erdős–Graham 1980, p. 40](https://mathweb.ucsd.edu/~ronspubs/80_11_number_theory.pdf#page=36)):
is there an absolute c > 0 such that, for every K > 1, every sufficiently large finite multiset A
of positive integers with Σ 1/a > K has a submultiset S with 0 ≤ 1 − Σ_S 1/a < e^{−cK}?
Let ε(K) be the best possible error. This package determines ε(K) exactly on a bounded range:

| range of K | ε(K) |
|---|---|
| 1 < K ≤ 7/6 | 1/6 |
| 7/6 < K ≤ 6/5 | 4/3 − K |
| 6/5 < K ≤ 41/30 | 2/15 |
| 41/30 < K ≤ 7/5 | 3/2 − K |
| 7/5 < K ≤ 47/30 | 1/10 |
| 47/30 < K ≤ 8/5 | 5/3 − K |
| 8/5 < K ≤ 59/30 | 1/15 |
| 59/30 < K ≤ 1007/510 | 61/30 − K (reaches 1/17) |

The minimum is attained, and N₀ = 121 terms suffice throughout. A second cutoff extends the last
line to K = 89/45, where it equals 1/18, with N₀ = 137. Denominators and multiplicities are
unrestricted. The proof is in [SUBMISSION_DRAFT.md](SUBMISSION_DRAFT.md).

![Certified error function](figures/error_function.png)

![The five undominated multisets](figures/frontier.png)

## What is checked, and how

| Step | Lean 4 kernel | Other evidence |
|---|---|---|
| Five witnesses: admissible, exact Σ and f (all submultisets) | **yes** (`rows_ok`) | brute force in `verify.py`, `witness.py` |
| Envelope of the five rows = displayed formula, ≥ 1/17, for every rational K in (1, 1007/510] | **yes** (`claim`) | `verify.py` at 43 points; endpoint argument in `replay.py` |
| Same on (1, 89/45] with ≥ 1/18 | **yes** (`claimExt`) | `replay.py` |
| Lean rows and formula are those of `claims.json` | n/a | `witness.py` |
| No other admissible multiset contributes more (419,133 at R = 16; 1,040,173 at R = 17) | **no** | three separate exact searches: `verify.py`, `replay.py`, `independent_enum.py` |
| Reduction from all multisets to the finite maximum (padding, cutoff identity, N₀) | **no** | written proof; finite spot checks in `verify.py` |
| Rational K to real K | **no** | continuity of piecewise-linear functions |
| Finite test of ε(K) without the reduction | no | `direct_check.py` (bounded multisets) |

There is no Mathlib, `sorry`, `native_decide` or added axiom. `#print axioms` shows only Lean's
standard `propext`, `Classical.choice` and `Quot.sound`; `endpoints` uses none. A kernel evaluation
of the exhaustive search was tried and abandoned: even the cutoff R = 12, with 11,445 multisets,
exceeded the kernel's limits (timeout after 157 s, 55 GB), and R = 16 is far larger.

## Reproduction

```sh
lake build                                   # Lean 4.37.1, a few seconds
python3 checks/verify.py checks/claims.json  # about 20 s, exit 0, ALL PASS
python3 checks/verify.py checks/claims.json --self-test   # SELF-TEST PASS
python3 checks/witness.py                    # WITNESS CHECK PASSED
python3 checks/witness.py --self-test        # SELF-TEST PASSED
python3 checks/replay.py                     # about 30 s, REPLAY PASSED
python3 checks/independent_enum.py 16 6      # about 15 s, mismatches=[]
python3 checks/check_draft.py                # draft matches the certificates
python3 checks/direct_check.py --self-test && python3 checks/direct_check.py 40 8 6
python3 figures/generate_figures.py          # needs matplotlib
```

| File | Content |
|---|---|
| `Challenge.lean` | definitions and statements, with a header listing what is and is not covered |
| `Solution.lean` | proofs (`decide +kernel`, `omega`) |
| `checks/claims.json`, `checks/claims_R17.json` | certificates for R = 16 and R = 17 |
| `checks/verify.py` | main verifier with planted-error self-test |
| `checks/replay.py` | sparse search printed in the draft, both cutoffs |
| `checks/independent_enum.py` | enumeration from the largest denominator down, all gaps |
| `checks/witness.py` | ties Lean data to the certificate; self-test |
| `checks/check_draft.py` | compares the draft's formula, table and numbers with the certificates |
| `checks/direct_check.py` | bounded direct test, independent of the reduction |

## Scope and limitations

- **Relevance.** #312 asks whether ε(K) ≤ e^{−cK} for large K. This result determines ε(K) only for
  K ≤ 1007/510 (89/45 with the extension) and gives no information about the growth rate.
- **Not kernel-checked.** The exhaustive search showing that no other multiset beats the five rows
  is checked by three separate exact Python programs, not by Lean. The reduction from arbitrary
  multisets to the finite maximum is a written proof. The step from rational to real K is not
  formalized. A referee rerunning only Lean would therefore check a part of the claim, not all of it.
- **Statement.** The catalogue page displayed e^{−c/K} on 27 December 2026; read literally, that
  version is trivial (ε(K) ≤ 1/2 by a greedy argument). The draft follows the 1980 book, which has
  e^{−cK}, as do Formal Conjectures and Erdős Problem a Day.
- **Prior work.** No earlier statement of this formula was found in a bounded search (see
  `POST_REVIEW.md`). The witnesses {2,3,3} and {2,3,3,5,5,5,5} appear individually in earlier
  sources, and capped finite tables exist (Balsa). No priority is claimed.
- No human has independently checked the work.
