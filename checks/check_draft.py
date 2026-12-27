"""Compare the printed theorem, table and extension against the two certificates."""
import json
from fractions import Fraction as F
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parent.parent


def check(ok, label):
    if not ok:
        raise ValueError(label)


def piece(p):
    return F(p['lo']), F(p['hi']), p['kind'], F(p['c'])


def value(p, k):
    return p[3] - (k if p[2] == 'line' else 0)


def verify_draft(d, primary, extension):
    check(len(d) <= 20000 and len(d.split('## AI tools used\n')[1].strip()) <= 400,
          'form length limits')
    check('**Public name** Txena' in d, 'public name')
    check(d.count(r'\begin{cases}') == d.count(r'\end{cases}') == 1, 'one formula')
    body = d.split(r'\begin{cases}')[1].split(r'\end{cases}')[0]
    got = []
    for line in body.split('\\\\'):
        parsed = re.fullmatch(r'\s*(\d+/\d+)(-K)?,\s*&\s*(\d+(?:/\d+)?)<K\\le\s+(\d+/\d+)\s*[,.]?\s*', line)
        check(parsed, f'bad formula line {line!r}')
        c, slope, lo, hi = parsed.groups()
        got.append((F(lo), F(hi), 'line' if slope else 'const', F(c)))
    check(got == list(map(piece, primary['pieces'])), 'formula')
    check(got[0][0] == 1 and got[-1][1] == F(primary['Kmax']), 'domain')
    for a, b in zip(got, got[1:]):
        check(a[0] < a[1] == b[0] < b[1] and value(a, a[1]) == value(b, b[0]), 'join')
    check(value(got[-1], got[-1][1]) == F(primary['delta']), 'endpoint')

    rows = [s for s in d.splitlines() if s.startswith('|') and s.endswith('|')]
    check(len(rows) == len(primary['frontier']) + 2, 'row count')
    for row, p in zip(rows[2:], primary['frontier']):
        fields = [x.strip() for x in row.split('|')[1:-1]]
        witness = '{' + ','.join(map(str, p['B'])) + '}'
        check(fields == [witness, p['Sigma'], str(1 - F(p['gap'])), p['gap']], row)

    extended = list(map(piece, extension['pieces']))
    lo, _, kind, c = got[-1]
    end = F(extension['Kmax'])
    check(extended == got[:-1] + [(lo, end, kind, c)] and end > got[-1][1],
          'only the right endpoint changes')
    check(extension['frontier'] == primary['frontier'], 'same frontier')
    for cert, pieces in [(primary, got), (extension, extended)]:
        R, k = cert['R'], F(cert['Kmax'])
        delta = F(1, R + 1)
        check(value(pieces[-1], k) == delta == F(cert['delta']), 'cutoff')
        check(f"$R={R}$" in d and f"{cert['count']:,}" in d and
              f"$N_0={1 + R*(R-1)//2}$" in d, f'R={R} count or size')
        check(str(k) in d and '$' + str(delta) + '$' in d, f'R={R} endpoint in text')
    check('$' + f'{c}-K$ continues to $K={end}$' in d, 'extension in text')
    check(value(next(p for p in got if p[0] < F(3, 2) <= p[1]), F(3, 2)) == 1 - F(9, 10)
          and '$(9/10,1]$' in d, 'summary example')
    print(f'{len(got)} pieces, {len(rows)-2} rows, joins, counts, sizes and extension PASS')


if __name__ == '__main__':
    verify_draft((ROOT / "SUBMISSION_DRAFT.md").read_text(encoding='utf-8'),
                 json.loads((ROOT / "checks" / "claims.json").read_text()),
                 json.loads((ROOT / "checks" / "claims_R17.json").read_text()))
