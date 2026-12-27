#!/usr/bin/env python3
"""Recompute both cutoffs from scratch with the sparse search printed in SUBMISSION_DRAFT.md.

  python3 checks/replay.py      # about a minute; exit 0 and REPLAY PASSED on success

For R = 16 and R = 17 it counts the admissible multisets on {2..R} with gap at least 1/(R+1),
extracts the undominated (gap, Sigma) pairs with Sigma > 1, and compares count and pairs with
checks/claims.json and checks/claims_R17.json. It then proves the piecewise formula on each range
by the endpoint argument: every contribution min(g, g + Sigma - K) is nonincreasing and drops by at
most the length of an interval, so matching values at both ends of each piece force the piece.
It does not share code with verify.py (bitsets over multiplicity vectors) or independent_enum.py.
"""
import json
import sys
from bisect import bisect_right
from fractions import Fraction as F
from math import lcm
from pathlib import Path

HERE = Path(__file__).resolve().parent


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
            if (L - w - sums[j - 1]) * (R + 1) < L:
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
    return n, rows[::-1]


def formula_ok(cert, rows):
    R = cert['R']
    delta = F(1, R + 1)
    start = F(1)
    value = None
    for p in cert['pieces']:
        lo, hi, c = F(p['lo']), F(p['hi']), F(p['c'])
        if lo != start or not lo < hi or p['kind'] not in ('const', 'line'):
            return False
        for k in (lo, hi):
            value = c if p['kind'] == 'const' else c - k
            if value != max(min(g, g + s - k) for g, s in rows) or value < delta:
                return False
        start = hi
    return start == F(cert['Kmax']) and value == delta


if __name__ == '__main__':
    ok = True
    for R, name in ((16, 'claims.json'), (17, 'claims_R17.json')):
        cert = json.loads((HERE / name).read_text())
        n, rows = replay(R)
        claimed = [(F(p['gap']), F(p['Sigma'])) for p in cert['frontier']]
        good = cert['R'] == R and n == cert['count'] and rows == claimed and formula_ok(cert, rows)
        print(f'R={R} count={n} pairs={[(str(g), str(s)) for g, s in rows]} '
              f'formula through {cert["Kmax"]}: {"PASS" if good else "FAIL"}', flush=True)
        ok &= good
    print('REPLAY PASSED' if ok else 'REPLAY FAILED')
    sys.exit(0 if ok else 1)
