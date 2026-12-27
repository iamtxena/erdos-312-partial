#!/usr/bin/env python3
"""Round 6 audit: enumerate multiplicity vectors from R DOWN to 2, split by prefix over
worker processes, and evaluate the printed theorem on ALL (gap, Sigma) pairs (no frontier filter).
Exact integers/Fractions only.  Usage: python3 independent_enum.py [R=16] [workers=6]"""
import sys
from fractions import Fraction as F
from math import lcm
from multiprocessing import Pool

R = int(sys.argv[1]) if len(sys.argv) > 1 else 16
W = int(sys.argv[2]) if len(sys.argv) > 2 else 6
L = lcm(*range(1, R + 1))
MASK = (1 << (L + 1)) - 1
STOP = R - 4          # prefixes fix the multiplicities of R, R-1, ..., STOP+1


def children(a, bits, tot):
    """All admissible multiplicities 0..a-1 of a; pruned once the gap drops below 1/(R+1)."""
    w = L // a
    for m in range(a):
        if m:
            bits = (bits | bits << w) & MASK
            tot += w
            if (L + 1 - bits.bit_length()) * (R + 1) < L:
                return
        yield m, bits, tot


def prefixes():
    level = [((), 1, 0)]
    for a in range(R, STOP, -1):
        level = [(ms + (m,), b, t) for ms, bits, tot in level for m, b, t in children(a, bits, tot)]
    return [ms for ms, _, _ in level]


def work(ms):
    bits, tot = 1, 0
    for a, m in zip(range(R, STOP, -1), ms):
        for _ in range(m):
            bits = (bits | bits << (L // a)) & MASK
            tot += L // a
    best, n = {}, 0

    def go(a, bits, tot):
        nonlocal n
        if a == 1:
            n += 1
            g = L + 1 - bits.bit_length()
            if best.get(g, -1) < tot:
                best[g] = tot
            return
        for _, b, t in children(a, bits, tot):
            go(a - 1, b, t)
    go(STOP, bits, tot)
    return n, best


def theorem(K, Kmax):
    for hi, line, c in [(F(7, 6), 0, F(1, 6)), (F(6, 5), 1, F(4, 3)), (F(41, 30), 0, F(2, 15)),
                        (F(7, 5), 1, F(3, 2)), (F(47, 30), 0, F(1, 10)), (F(8, 5), 1, F(5, 3)),
                        (F(59, 30), 0, F(1, 15)), (Kmax, 1, F(61, 30))]:
        if K <= hi:
            return c - K if line else c


if __name__ == '__main__':
    P = prefixes()
    total, best = 0, {}
    with Pool(W) as pool:
        for n, b in pool.imap_unordered(work, P, chunksize=4):
            total += n
            for g, t in b.items():
                if best.get(g, -1) < t:
                    best[g] = t
    pairs = [(F(g, L), F(t, L)) for g, t in best.items()]
    Kmax = F(61, 30) - F(1, R + 1)
    ends = [F(1), F(7, 6), F(6, 5), F(41, 30), F(7, 5), F(47, 30), F(8, 5), F(59, 30), Kmax]
    pts = sorted(set(ends + [(a + b) / 2 for a, b in zip(ends, ends[1:])]
                     + [1 + (Kmax - 1) * F(i, 24) for i in range(1, 25)]))
    bad = [K for K in pts if max(g - max(F(0), K - s) for g, s in pairs) != theorem(K, Kmax)]
    print(f'R={R} prefixes={len(P)} count={total} distinct gaps={len(pairs)} points={len(pts)} mismatches={bad}')
    sys.exit(1 if bad or total != {16: 419133, 17: 1040173}.get(R, total) else 0)
