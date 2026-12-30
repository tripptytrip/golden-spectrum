"""Verify the GS17 arithmetic descriptions and expand the closed polynomial.
The polynomial itself uses no measured distance or joint count as input.
"""
from pathlib import Path
import csv
import re

HERE = Path(__file__).resolve().parent
PR = HERE.parent / 'gs16'
if not __debug__:
    raise RuntimeError('Run without -O')


def read(file):
    with file.open() as f:
        return list(csv.DictReader(f))


def check_formulas():
    src = (HERE/'note'/'geometry.tex').read_text()
    common = {}
    primes = read(PR/'primes.csv')
    for line in src.splitlines():
        if re.fullmatch(r'\d+(&\d+){9}\\\\', line):
            vals = list(map(int, line[:-2].split('&')))
            for pos, p, d, mask, offset in [vals[:5], vals[5:]]:
                r = primes[pos-1]
                assert (p, d) == (int(r['prime']), int(r['order']))
                common[pos] = (mask, offset)
    unit = [12, 13, 14, 15, 16, 18]
    for field in ['prime', 'order']:
        assert ('&'+'&'.join(primes[j-1][field] for j in unit)+r'\\') in src
    assert sorted(common) == list(range(1, 12)) + [17]
    rows = read(PR/'words.csv')
    seen = set()
    for r in rows:
        m, a = int(r['mask']), int(r['unit'])
        s = [None] + [1-2*((m >> j) & 1) for j in range(10)]
        f = s[3]+s[4]-s[6]+s[7]-s[9]
        values = [f+s[1], f-s[1], f+s[7]+s[6], f+s[7]-s[6], f-s[7]+1, f-s[7]-1]
        bits = {i: (m & mask).bit_count() % 2 ^ offset for i,(mask,offset) in common.items()}
        seen.add(tuple(bits[j] for j in sorted(bits)))
        bits.update({j: int(v % 3 == a) for j, v in zip(unit, values)})
        assert ''.join(str(bits[i]) for i in range(1,19)) == r['answers']
    assert len(seen) == 512 and len(rows) == 1536
    print('All 27,648 answers agree with the printed prime masks and unit formulas.')


def mul(*args):
    d = [1]
    for x in args:
        z = [0]*(len(d)+len(x)-1)
        for i, a in enumerate(d):
            for j, b in enumerate(x):
                z[i+j] += a*b
        d = z
    return d


def add(*args):
    d = [0]*max(map(len, args))
    for x in args:
        for i, v in enumerate(x):
            d[i] += v
    return d


def exact_div(p, n):
    assert all(a % n == 0 for a in p)
    return [a//n for a in p]


def distance_polynomial():
    g = [1,0,6,0,1]
    E = mul(g,g,[1,0,3])
    E0 = exact_div(add(E,mul([3],*([[1,0,-1]]*5))),4)
    O = mul([0,4],[0,1,0,1],[0,1,0,1],[0,3,0,1])
    L0, L1, L2 = [3,0,0,0,6], [1,0,4,0,4], [0,0,6,0,3]
    return add([0,0,0,0,1536], mul([256], add(
        mul(add(E0,[-1]),L0), mul([3],O,L1), mul(add(E,mul([-1],E0),O),L2))))


if __name__ == '__main__':
    check_formulas()
    table = {i:k for i,k in enumerate(distance_polynomial()) if k}
    assert table == {int(r['distance']):int(r['unordered_pairs']) for r in read(PR/'distances.csv')}
    src = (HERE/'note'/'geometry.tex').read_text()
    assert '&'.join(format(v, ',') for v in table.values()) in src
    print('Distance polynomial (degree, count)', list(table.items()))
    print('The closed formula accounts for all', sum(table.values()), 'pairs.')
