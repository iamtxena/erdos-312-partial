#!/usr/bin/env python3
"""Tie the Lean statement to the certificate, and recheck the five witnesses by brute force.

  python3 checks/witness.py              # exit 0 and WITNESS CHECK PASSED on success
  python3 checks/witness.py --self-test  # planted errors must be rejected

1. Parses `rows` and `formula` from Challenge.lean. The Lean rows must be exactly the frontier of
   checks/claims.json (same multisets, Sigma, f = 1 - gap), in units of 1/11220. The eight Lean
   formula branches must be exactly the eight pieces of claims.json.
2. For each witness, Sigma and f are recomputed over all submultisets with Fractions.
3. The formula's joins agree, and its values at 1007/510 and 89/45 are 1/17 and 1/18.
Standard library only, exact arithmetic only.
"""
import itertools
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
U = 11220


def parse_lean(text):
    rows = [([int(x) for x in b.split(',')], int(s), int(f))
            for b, s, f in re.findall(r'⟨\[([0-9, ]+)\], (\d+), (\d+)⟩', text)]
    body = text.split('def formula')[1].split('/-- The kernel-checked')[0]
    branches = []
    for line in body.splitlines():
        m = re.search(r'if (\d+) \* n ≤ (\d+) \* d then (\d+) \* d(?: - 11220 \* n)?', line)
        e = re.search(r'else (\d+) \* d - 11220 \* n', line)
        if m:
            branches.append((F(int(m.group(2)), int(m.group(1))), F(int(m.group(3)), U),
                             'line' if '- 11220 * n' in line else 'const'))
        elif e:
            branches.append((None, F(int(e.group(1)), U), 'line'))
    return rows, branches


def brute(B):
    best = F(0)
    for mask in itertools.product((0, 1), repeat=len(B)):
        s = sum((F(1, b) for b, t in zip(B, mask) if t), F(0))
        if best < s <= 1:
            best = s
    return sum((F(1, b) for b in B), F(0)), best


def check(lean_text, claims, verbose=True):
    errors = []
    rows, branches = parse_lean(lean_text)
    fr = claims['frontier']
    if len(rows) != len(fr):
        errors.append(f'{len(rows)} Lean rows, {len(fr)} certificate rows')
    for (B, s, f), p in zip(rows, fr):
        if B != p['B'] or F(s, U) != F(p['Sigma']) or 1 - F(f, U) != F(p['gap']):
            errors.append(f'Lean row {B} {s} {f} != certificate {p}')
        S, M = brute(B)
        if S != F(s, U) or M != F(f, U):
            errors.append(f'witness {B}: brute force Sigma={S} f={M}, Lean {F(s, U)} {F(f, U)}')
        if any(not 2 <= a <= 16 or B.count(a) >= a for a in B):
            errors.append(f'witness {B} not admissible')
    pcs = claims['pieces']
    if len(branches) != len(pcs):
        errors.append(f'{len(branches)} Lean branches, {len(pcs)} pieces')
    for (hi, c, kind), p in zip(branches, pcs):
        if kind != p['kind'] or c != F(p['c']) or (hi is not None and hi != F(p['hi'])):
            errors.append(f'Lean branch {hi} {c} {kind} != piece {p}')
    if branches and branches[-1][0] is None and len(branches) == len(pcs):
        def val(i, k):
            return branches[i][1] - (k if branches[i][2] == 'line' else 0)
        for i in range(len(branches) - 1):
            if val(i, branches[i][0]) != val(i + 1, branches[i][0]):
                errors.append(f'discontinuous at {branches[i][0]}')
        if val(len(branches) - 1, F(claims['Kmax'])) != F(1, 17) or val(len(branches) - 1, F(89, 45)) != F(1, 18):
            errors.append('end values are not 1/17 and 1/18')
    else:
        errors.append('formula has no final else branch')
    for e in errors:
        if verbose:
            print('VIOLATION:', e)
    return not errors


def self_test(text, claims):
    planted = [
        ('row f off by one unit', text.replace('15334, 9724', '15334, 9725')),
        ('row multiset changed', text.replace('[2, 3, 3, 5, 5, 5, 5]', '[2, 3, 3, 5, 5, 5]')),
        ('plateau 1/6 changed', text.replace('then 1870 * d', 'then 1871 * d')),
        ('breakpoint 59/30 moved', text.replace('30 * n ≤ 59 * d', '30 * n ≤ 60 * d')),
        ('row 3/44 dropped', re.sub(r'\s*⟨\[2, 3, 3, 4, 11, 11\], 17935, 10455⟩,', '', text)),
    ]
    ok = True
    for name, t in planted:
        if t == text:
            print('SELF-TEST FAIL: mutation did not apply:', name)
            ok = False
            continue
        rejected = not check(t, claims, verbose=False)
        print(f'planted [{name}]: rejected = {rejected}')
        ok &= rejected
    c = json.loads(json.dumps(claims))
    c['frontier'][1]['gap'] = '1/6'
    rejected = not check(text, c, verbose=False)
    print(f'planted [certificate gap changed]: rejected = {rejected}')
    ok &= rejected
    control = check(text, claims, verbose=False)
    print('genuine control passes:', control)
    ok &= control
    print('SELF-TEST', 'PASSED' if ok else 'FAILED')
    return ok


if __name__ == '__main__':
    text = (ROOT / 'Challenge.lean').read_text(encoding='utf-8')
    claims = json.loads((ROOT / 'checks' / 'claims.json').read_text())
    if '--self-test' in sys.argv:
        sys.exit(0 if self_test(text, claims) else 1)
    ok = check(text, claims)
    print('WITNESS CHECK PASSED' if ok else 'WITNESS CHECK FAILED')
    sys.exit(0 if ok else 1)
