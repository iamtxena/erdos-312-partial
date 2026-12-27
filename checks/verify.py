#!/usr/bin/env python3
"""Independent exact verifier for the Erdos #312 partial result (claims.json).

Claim: with R=claims['R'], delta=1/(R+1), the envelope
    E_R(K) = max over multisets B on {2..R} (mult m_a <= a-1) of  1 - M(B) - max(0, K - Sigma(B))
(M(B) = largest sub-multiset reciprocal sum <= 1, Sigma(B) = total reciprocal sum)
equals the claimed piecewise-linear formula on (1, Kmax], and E_R >= delta there.
By the lemma in SUBMISSION_DRAFT.md this gives eps(K) = formula(K) on (1, Kmax].

Checks (integers / Fractions only, no floats):
  A. every frontier witness B: Sigma(B), M(B) by brute force over all sub-multisets;
  B. full re-enumeration (independent code) of all B with 1-M(B) >= delta; the Pareto
     frontier restricted to Sigma>1 must equal the claimed frontier;
  C. envelope == claimed formula on (1, Kmax] (exact check at all breakpoints + midpoints),
     formula >= delta on that interval, formula(Kmax) == delta;
  D. randomized sanity check of the structural lemma on explicit multisets.
Usage: python3 verify.py [claims.json]      python3 verify.py --self-test
"""
import argparse, sys, json, random, copy, itertools, subprocess
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F
from math import lcm


def sigma(B):
    return sum((F(1, a) for a in B), F(0))


def maxsub_brute(B):
    """Largest sub-multiset reciprocal sum <= 1, by exhaustive enumeration."""
    from collections import Counter
    c = sorted(Counter(B).items())
    best = F(0)
    for ks in itertools.product(*[range(m + 1) for _, m in c]):
        s = sum((F(k, a) for k, (a, _) in zip(ks, c)), F(0))
        if best < s <= 1:
            best = s
    return best


def enumerate_frontier(R):
    """All multisets on {2..R}, m_a<=a-1, with 1-M(B) >= 1/(R+1); return Pareto frontier
    {(gap0, Sigma)} (max Sigma for each gap0, then non-dominated)."""
    L = 1
    for a in range(2, R + 1):
        L = lcm(L, a)
    mask = (1 << (L + 1)) - 1
    need = F(1, R + 1)
    best = {}
    count = [0]

    def rec(a, bits, tot):
        if a > R:
            count[0] += 1
            g = F(L - (bits.bit_length() - 1), L)
            S = F(tot, L)
            if best.get(g, F(-1)) < S:
                best[g] = S
            return
        rec(a + 1, bits, tot)                      # m_a = 0
        step = L // a
        b, t = bits, tot
        for m in range(1, a):                      # m_a = m
            b = (b | (b << step)) & mask
            t += step
            if F(L - (b.bit_length() - 1), L) < need:   # gap only shrinks when B grows
                break
            rec(a + 1, b, t)

    rec(2, 1, 0)
    fr = []
    for g in sorted(best, reverse=True):
        if not fr or best[g] > fr[-1][1]:
            fr.append((g, best[g]))
    return fr, count[0]


def envelope(P, K):
    return max(g - max(F(0), K - S) for g, S in P)


def formula(pieces, K):
    for p in pieces:
        lo, hi = F(p['lo']), F(p['hi'])
        if lo <= K <= hi:
            c = F(p['c'])
            return c if p['kind'] == 'const' else c - K
    raise ValueError('K outside formula domain')


def frontier_mismatch(enumerated, claimed):
    """Core test of check B: None if the Sigma>1 parts agree exactly, else a message."""
    e = sorted((g, S) for g, S in enumerated if S > 1)
    c = sorted(claimed)
    return None if e == c else f'enumerated frontier {e} != claimed {c}'


def check_claims(cl, full_enum=True, lemma_tests=300, verbose=True, enumeration=None):
    """enumeration: optional precomputed enumerate_frontier(R) result (used by --self-test
    so that several planted claims can go through check B after a single enumeration)."""
    ok = True
    def fail(msg):
        nonlocal ok
        ok = False
        if verbose:
            print('VIOLATION:', msg)
    R = cl['R']
    if type(R) is not int or R < 2:
        fail('invalid R')
        return False
    delta = F(cl['delta'])
    if delta != F(1, R + 1):
        fail('delta != 1/(R+1)')
    P = []
    # --- A: witnesses
    for p in cl['frontier']:
        B = p['B']
        if any(type(a) is not int or a < 2 or a > R for a in B) or any(B.count(a) > a - 1 for a in set(B)):
            fail(f'witness {B} not admissible')
            continue
        S, M = sigma(B), maxsub_brute(B)
        if S != F(p['Sigma']) or 1 - M != F(p['gap']):
            fail(f'witness {B}: Sigma={S}, gap0={1-M}, claimed {p["Sigma"]},{p["gap"]}')
        P.append((F(p['gap']), F(p['Sigma'])))
    if not P:
        fail('empty frontier cannot certify a positive bound')
    if not ok:
        return False
    if verbose:
        print(f'A: checked {len(P)} frontier witnesses by brute force')
    # --- B: enumeration
    if full_enum:
        fr, n = enumeration if enumeration is not None else enumerate_frontier(R)
        if n != cl['count']:
            fail(f'enumerated {n} multisets, claimed {cl["count"]}')
        fr1 = [(g, S) for g, S in fr if S > 1]
        msg = frontier_mismatch(fr, P)
        if msg:
            fail(msg)
        if verbose:
            print(f'B: enumerated {n} admissible B (gap0>=1/{R+1}); Sigma>1 frontier: '
                  + ', '.join(f'({g},{S})' for g, S in fr1))
    # --- C: envelope vs formula
    Kmax = F(cl['Kmax'])
    pcs = cl['pieces']
    if not pcs or F(pcs[0]['lo']) != 1 or F(pcs[-1]['hi']) != Kmax:
        fail('formula domain is not [1,Kmax]')
        return False
    for p in pcs:
        if p['kind'] not in ('line', 'const') or F(p['lo']) >= F(p['hi']):
            fail(f'invalid piece {p}')
            return False
    for x, y in zip(pcs, pcs[1:]):
        if F(x['hi']) != F(y['lo']):
            fail('formula pieces not contiguous')
            return False
        join = F(x['hi'])
        if formula([x], join) != formula([y], join):
            fail(f'formula discontinuous at {join}')
    if P:
        pts = {F(1), Kmax} | {S for _, S in P} | {g2 + S2 - g for g, _ in P for g2, S2 in P}
        pts |= {F(p['lo']) for p in pcs} | {F(p['hi']) for p in pcs}
        pts = sorted(k for k in pts if 1 <= k <= Kmax)
        tests = list(pts) + [(a + b) / 2 for a, b in zip(pts, pts[1:])]
        for K in tests:
            try:
                fv = formula(pcs, K)
            except ValueError:
                fail(f'formula undefined at {K}')
                continue
            if fv != envelope(P, K):
                fail(f'formula({K})={fv} != envelope {envelope(P, K)}')
            if fv < delta:
                fail(f'formula({K})={fv} < delta')
        if formula(pcs, Kmax) != delta:
            fail('formula(Kmax) != delta')
        if verbose and ok:
            print(f'C: envelope == formula at {len(tests)} points of [1,{Kmax}] '
                  f'(all breakpoints and midpoints); min value = delta = {delta}')
    # --- D: lemma sanity on random explicit multisets
    rng = random.Random(312)
    for _ in range(lemma_tests):
        A = [rng.choice([2, 3, 3, 4, 5, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 17, 20, 24, 30])
             for _ in range(rng.randint(1, 9))]
        Rt = rng.randint(2, 8); dl = F(1, Rt + 1)
        Bb = [a for a in A if a <= Rt]; T = sigma([a for a in A if a > Rt])
        f = maxsub_brute(A)
        if not (f > 1 - dl or f == maxsub_brute(Bb) + T):
            fail(f'lemma violated on {A}, R={Rt}')
    # Equality must fall in the additive branch. Include a nonempty tail,
    # exact 1, empty input, a unit denominator and a very small added term.
    edges = [([], 2), ([1], 2), ([3, 3], 2), ([2, 4], 3), ([2, 3, 3, 12], 11),
             ([2, 2], 2), ([2, 3, 3, 10**12], 16), ([17]*16, 16)]
    if lemma_tests:
        for A, Rt in edges:
            f = maxsub_brute(A)
            if 1 - f >= F(1, Rt + 1):
                if f != maxsub_brute([a for a in A if a <= Rt]) + sigma(a for a in A if a > Rt):
                    fail(f'boundary split violated on {A}, R={Rt}')
    if verbose and ok and lemma_tests:
        print(f'D: gap >= delta implies f(A) = f(B)+T on {lemma_tests} seeded samples and {len(edges)} edge cases')
    return ok


def self_test(cl):
    # Run the actual CLI on a bad witness and its restoration. A crash or
    # usage error must not be mistaken for successful detection.
    def replay(data):
        return subprocess.run([sys.executable, __file__, '-'], text=True,
                              input=json.dumps(data), stdout=subprocess.PIPE)

    # The genuine control (a full CLI run) proceeds in a second process while this
    # process does its own enumeration for the check-B cases below.
    pool = ThreadPoolExecutor(1)
    control_job = pool.submit(replay, cl)

    c1 = copy.deepcopy(cl)
    c1['frontier'][0]['B'] = [2, 3, 3, 3]
    bad = replay(c1)
    reason = 'VIOLATION: witness [2, 3, 3, 3] not admissible'
    if bad.returncode != 10 or reason not in bad.stdout.splitlines():
        print('SELF-TEST FAIL: expected inadmissible witness rejection', bad.returncode, bad.stdout)
        return False
    print(reason, '(expected, exit 10)')
    enum = enumerate_frontier(cl['R'])
    control = control_job.result()
    if control.returncode != 0 or 'ALL PASS' not in control.stdout.splitlines():
        print('SELF-TEST FAIL: genuine control', control.returncode, control.stdout)
        return False
    print('CONTROL_OK: restored witness passed full verification, exit 0')
    bad_cases = []
    c2 = copy.deepcopy(cl); c2['frontier'][1]['gap'] = '1/6'                 # wrong gap for {2,3,3,5}
    bad_cases.append(('wrong gap claimed for {2,3,3,5}', c2))
    c3 = copy.deepcopy(cl); c3['pieces'][0]['hi'] = '71/60'; c3['pieces'][1]['lo'] = '71/60'
    bad_cases.append(('plateau 1/6 extended to 71/60', c3))
    c4 = copy.deepcopy(cl); c4['frontier'][0]['B'] = [2, 3, 4]; c4['frontier'][0]['Sigma'] = '13/12'
    c4['frontier'][0]['gap'] = '1/6'                                         # valid numbers, but breaks envelope
    bad_cases.append(('witness {2,3,4} (true gap 1/6 but Sigma 13/12) replacing {2,3,3}', c4))
    c5 = copy.deepcopy(cl); c5['pieces'][1]['kind'] = 'unknown'
    bad_cases.append(('unknown formula type', c5))
    allgood = True
    for name, c in bad_cases:
        r = check_claims(c, full_enum=False, lemma_tests=0, verbose=False)
        print(f'planted invalid [{name}]: rejected = {not r}')
        allgood &= (not r)
    # Check B: the genuine claims must pass it, and dropping any one frontier point must fail it.
    good_full = check_claims(cl, lemma_tests=0, verbose=False, enumeration=enum)
    print(f"genuine claims pass with full enumeration (R={cl['R']}, {enum[1]} multisets):", good_full)
    allgood &= good_full
    wrong_count = copy.deepcopy(cl)
    wrong_count['count'] -= 1
    rejected = not check_claims(wrong_count, lemma_tests=0, verbose=False, enumeration=enum)
    print('planted count off by one: rejected =', rejected)
    allgood &= rejected
    for i, p in enumerate(cl['frontier']):
        c = copy.deepcopy(cl); del c['frontier'][i]
        r = check_claims(c, lemma_tests=0, verbose=False, enumeration=enum)
        quick = check_claims(c, full_enum=False, lemma_tests=0, verbose=False)
        print(f"planted omission of frontier point {p['B']}: rejected = {not r}"
              + (' (only check B can see this one)' if quick else ''))
        allgood &= (not r)
    print('SELF-TEST', 'PASS' if allgood else 'FAIL')
    return allgood


def reject_inexact(token):
    raise ValueError(f'non-integer JSON number {token}, use an exact fraction string')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Verify the exact reciprocal-gap certificate.')
    parser.add_argument('certificate', nargs='?', default='claims.json')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    with (sys.stdin if args.certificate == '-' else open(args.certificate)) as stream:
        cl = json.load(stream, parse_float=reject_inexact, parse_constant=reject_inexact)
    if args.self_test:
        sys.exit(0 if self_test(cl) else 1)
    ok = check_claims(cl)
    print('ALL PASS' if ok else 'VERIFICATION FAILED')
    sys.exit(0 if ok else 10)
