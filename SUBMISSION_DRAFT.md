# Erdős #312 — Exact reciprocal gaps for small real thresholds

verdict: ready_to_submit

**Problem number** 312  
**Submission type** Partial result with an exact computational certificate  
**Public name** Txena

## Summary

For $1<K\le 1007/510$ we determine the best possible error in [Erdős Problem #312](https://www.erdosproblems.com/312) for **unrestricted positive integer denominators and multiplicities**. The error has four plateaus and four intervals of slope $-1$. For example, if the total reciprocal sum exceeds $3/2$, every multiset of at least 121 terms has a subsum in $(9/10,1]$. No larger lower endpoint works for all sufficiently large multisets. A second computation extends the last interval to $89/45$.

[Erdős and Graham, 1980, printed p. 40](https://mathweb.ucsd.edu/~ronspubs/80_11_number_theory.pdf#page=36) record an inverse-square bound and ask for an error strictly below $e^{-cK}$ with an absolute $c>0$. [Erdős Problem a Day](https://erdosproblemaday.com/problem/312) uses the same exponent. The [catalogue](https://www.erdosproblems.com/312) displayed $e^{-c/K}$ on 27 December 2026. Read literally, that version is trivial: if $\Sigma(A)>1$ and $1\notin A$, add terms until the next one would exceed 1, so the gap is below that term, at most $1/2<e^{-(\log 2)/K}$. We follow the original book.

## Exact theorem

For a finite multiset $A$ of positive integers put
$$
\Sigma(A)=\sum_{a\in A}1/a,\qquad
f(A)=\max_{S\subseteq A,\ \Sigma(S)\le1}\Sigma(S),\qquad
g(A)=1-f(A).
$$
All inclusions respect multiplicity, and the empty submultiset is allowed. For real $K>1$, let $\varepsilon(K)$ be the infimum of the $e>0$ for which some integer $N_0\ge1$ makes
$$
|A|\ge N_0,\quad\Sigma(A)>K\quad\Longrightarrow\quad g(A)<e
$$
hold for every such $A$.

**Theorem.** On the following range this infimum is a minimum, with $N_0=121$ sufficient throughout.
$$
\varepsilon(K)=\begin{cases}
1/6, & 1<K\le 7/6,\\
4/3-K, & 7/6<K\le 6/5,\\
2/15, & 6/5<K\le 41/30,\\
3/2-K, & 41/30<K\le 7/5,\\
1/10, & 7/5<K\le 47/30,\\
5/3-K, & 47/30<K\le 8/5,\\
1/15, & 8/5<K\le 59/30,\\
61/30-K, & 59/30<K\le 1007/510 .
\end{cases}
$$
Adjacent expressions agree at the joins. The last value is $1/17$, hence $\varepsilon(K)\le1/17$ for every $K\ge1007/510$ by monotonicity.

## Proof of the finite reduction

**Padding.** Put $G(K)=\sup_{\Sigma(A)>K}g(A)$ over all finite multisets. Every $e>G(K)$ works even with $N_0=1$. Conversely, if $e<G(K)$ choose $A$ with $g(A)>e$ and choose $0<\eta<g(A)-e$. For any proposed $N_0$ append $N_0$ copies of $\lceil N_0/\eta\rceil$. Their total is at most $\eta$. Every legal subsum uses at most $f(A)$ from $A$, so the enlarged multiset still has gap greater than $e$. Thus $\varepsilon(K)=G(K)$.

**Cutoff.** Fix an integer $R\ge2$ and let $\delta=1/(R+1)$. Write $B$ for the part of $A$ with denominators at most $R$, and $T=\Sigma(A)-\Sigma(B)$. Then
$$
g(A)\ge\delta\quad\Longrightarrow\quad f(A)=f(B)+T.
$$
Indeed, remove one denominator $a>R$ from $A$ to obtain $A'$. Since $f(A')\le f(A)\le1-\delta$, an optimal subsum of $A'$ can accept $1/a\le\delta$ without exceeding 1. Conversely every legal subsum of $A$ contributes at most $f(A')+1/a$. Hence $f(A)=f(A')+1/a$. Removal cannot decrease the gap, so iterate. This argument includes equality at the cutoff.

**Finite maximum.** Let $\mathcal B_R$ consist of multisets on $\{2,\ldots,R\}$ with multiplicities $m_a<a$. Define $x_+=\max(x,0)$ and
$$
E_R(K)=\max_{B\in\mathcal B_R}\bigl(g(B)-(K-\Sigma(B))_+\bigr).
$$
For every $K>1$,
$$
E_R(K)\le G(K)\le\max\{\delta,E_R(K)\}.
$$

For the lower bound use $A=B$ if $\Sigma(B)>K$. Otherwise append $u$ copies of $v$ for positive integers $u,v$ with $u/v>K-\Sigma(B)$. Since $f(A)\le f(B)+u/v$, letting these rationals decrease to $K-\Sigma(B)$ gives the desired bound, including when $\Sigma(B)=K$.

For the upper bound consider any $A$ with $\Sigma(A)>K$. Only $g(A)\ge\delta$ needs attention. A denominator 1 or $a$ copies of $a$ would give exact sum 1, so $B\in\mathcal B_R$. By the cutoff identity,
$$
g(A)=g(B)-T\le g(B)-(K-\Sigma(B))_+\le E_R(K).
$$
Moreover, if $|A|>R(R-1)/2=\sum_{a=2}^R(a-1)$ then $T>0$ in this case. Since also $T>K-\Sigma(B)$, the first inequality is **strict**. Whenever $E_R(K)\ge\delta$, we therefore have $\varepsilon(K)=E_R(K)$ and $g(A)<\varepsilon(K)$ for all sufficiently large qualifying $A$, even when $E_R(K)=\delta$.

## Exact data and completion of the proof

At $R=16$, precisely 419,133 members of $\mathcal B_R$ have gap at least $1/17$, counting the empty multiset. If $\Sigma(B)\le1$, its contribution is $1-K<0$. Among the remaining candidates retain only pairs $(g(B),\Sigma(B))$ for which no other pair is at least as large in both coordinates and larger in one. Each contribution is nondecreasing in both coordinates. The complete list after this filtering is

| $B$ | $\Sigma(B)$ | $f(B)$ | $g(B)$ |
|---|---:|---:|---:|
| {2,3,3} | 7/6 | 5/6 | 1/6 |
| {2,3,3,5} | 41/30 | 13/15 | 2/15 |
| {2,3,3,5,5} | 47/30 | 9/10 | 1/10 |
| {2,3,3,4,11,11} | 211/132 | 41/44 | 3/44 |
| {2,3,3,5,5,5,5} | 59/30 | 14/15 | 1/15 |

For a row $(g,s)$ the contribution is $\min(g,g+s-K)$. Rows three and four both have $g+s=5/3$, so row four never improves on row three. For rows one, two, three and five, the descending lines have intercepts $4/3,3/2,5/3,61/30$. The first three meet the next plateaus at $6/5,7/5,8/5$ respectively. This gives the displayed formula. Equivalently, one can check the maximum at the nine endpoints, including the right limit at 1. A maximum of nonincreasing 1-Lipschitz functions has both properties, so a drop of zero or the full interval length forces the entire intervening piece. The maximum stays at least $1/17$ throughout. All candidates discarded for smaller gap contribute strictly less, completing the proof.

**Extension at $R=17$.** There are 1,040,173 surviving multisets at threshold $1/18$ and the same five undominated pairs with $\Sigma(B)>1$. Thus the last line $61/30-K$ continues to $K=89/45$, where it equals $1/18$. The proof gives $N_0=137$ on the extended range and $\varepsilon(K)\le1/18$ thereafter.

## Reproduction

The following standalone Python code recomputes the counts and the five pairs $(g,\Sigma)$ for each cutoff. It appends denominators in nondecreasing order, giving each multiset one path. In units of $1/L$, with $L=\operatorname{lcm}(2,\ldots,R)$, the sorted list `sums` contains exactly the reachable numerators from 0 through $L$. When adding weight $w=L/b$, the largest new legal sum uses the largest old numerator at most $L-w$. If this makes the gap too small, no extension can restore it. This automatically prunes any branch containing $b$ copies of $b$. Finally, scanning totals in decreasing order retains a pair exactly when its gap exceeds all previous gaps.

```python
from bisect import bisect_right
from fractions import Fraction as F
from math import lcm

def replay(R):
    L = lcm(*range(2, R + 1))
    best = {}
    def visit(a, t, sums):
        count = 1
        if t > L:
            best[t] = max(best.get(t, 0), L - sums[-1])
        for b in range(a, R + 1):
            w = L // b
            j = bisect_right(sums, L - w)
            if (L - w - sums[j-1]) * (R + 1) < L:
                continue
            new = set(sums)
            new.update(x + w for x in sums[:j])
            count += visit(b, t + w, sorted(new))
        return count
    n = visit(2, 0, [0])
    rows = []
    for t in sorted(best, reverse=True):
        g = F(best[t], L)
        if not rows or g > rows[-1][0]:
            rows.append((g, F(t, L)))
    print(R, n, rows[::-1])

replay(16)
replay(17)
```

The export runs with Python 3.9 or later and the standard library; the figures need matplotlib. Run from the export root. The review used Python 3.14.4 and Lean 4.37.1.

```sh
lake build                                   # Challenge.lean, Solution.lean, no Mathlib
python3 checks/verify.py checks/claims.json  # about 20 s
python3 checks/verify.py checks/claims.json --self-test
python3 checks/witness.py && python3 checks/witness.py --self-test
python3 checks/replay.py                     # both cutoffs from scratch, about 30 s
python3 checks/independent_enum.py 16 6      # about 15 s
python3 checks/check_draft.py
```

- `verify.py` checks the five witnesses by brute force and independently enumerates the $R=16$ multiplicity vectors with integer bitsets in units of $1/720720$. It checks the count and frontier against `claims.json` and tests the formula at 43 rational points. `--self-test` makes the real checker reject $\{2,3,3,3\}$ with exit 10, accept the restored input, and reject ten further alterations, including each single-row omission.
- `replay.py` is the code above. It recomputes both cutoffs and proves each range by the endpoint argument. `independent_enum.py` enumerates from the largest denominator down and evaluates the formula on every surviving gap; it fails, as it should, with the too-small cutoff $R=12$.
- `witness.py` checks that the rows and formula in `Challenge.lean` are exactly those of `claims.json`. Lean then checks the witnesses against every submultiset and the envelope identity for every rational $K$ in each range.

## Scope and limitations

This is a computer-assisted partial result. It gives sharp errors on a bounded interval of real $K$. It does not settle the existence of a single $c>0$ for the original exponential bound as $K$ grows, and says nothing about large $K$.

**What is kernel-checked.** A standalone Lean 4 project with no Mathlib, `sorry` or `native_decide`, and only the standard axioms, proves two things. The five witnesses are admissible and have the stated $\Sigma$ and $f$, checked against every submultiset. For every rational $K$ in either range, the maximum of their contributions and that of the empty multiset equals the displayed formula, which is at least $1/17$, respectively $1/18$.

**What is not kernel-checked.** That no other admissible multiset contributes more is an exhaustive computer search over 419,133 multisets (1,040,173 at $R=17$). It is rerun by three separate exact Python programs in under a minute, but a kernel evaluation was far beyond reach. The reduction (padding, cutoff identity, size bound) is a written proof. The passage from rational to real $K$ uses continuity and is not formalized. No human referee has checked the work.

**Prior work checked on 27 December 2026.** [Samuel Korsky, Theorem 1 and §2](https://arxiv.org/pdf/2607.04157v2) gives a related maximal-subsum argument and reports a large-$K$ bound of $\exp(-c\sqrt{K\log K})$. [Cinna Davis’s project](https://github.com/1337isnot1337/solved-conjectures/tree/main/results/erdos-312-unit-fractions) reports $\exp(-c\sqrt K\log K)$. Neither estimate is used here. Two repositories by backlands420 (26 December 2026) prove the exponential bound for special families of denominators; the [discussion thread](https://www.erdosproblems.com/forum/thread/312) gives Kovač's lower-bound example. Neither gives values for small $K$. [Erdős Problem a Day](https://erdosproblemaday.com/problem/312) lists #312 as open, with its own attempt skipped and no submissions.

The first witness appears in [GCL’s example](https://grandchallenge.ai/MATH-PROGRAMME/erdos/problems/0312/) and the last in [Erdős–Graham, p. 41](https://mathweb.ucsd.edu/~ronspubs/80_11_number_theory.pdf#page=37) for a partition problem. [David Balsa’s table](https://github.com/davidbp87-droid/erdos-312-bounded-multiset-gap) covers $K=1,2,3,4$ for five configurations with capped denominators and multiplicities. It reports $1/6$ at $K=1$ and says the unrestricted problem is untouched. The contribution here is the sharp formula with no caps on denominators or multiplicities, including the strict size guarantee. We found no matching formula in the sources checked. This is a bounded search and establishes no priority.

## AI tools used

Claude Code (Claude Opus) developed the reduction, search, certificates and draft. OpenAI Codex (GPT-6.3 Astra) audited proof and sources and proved the strict size guarantee. Claude re-audited it, wrote the Lean check and reran all scripts. No personal mathematical verification by Txena is represented here.
