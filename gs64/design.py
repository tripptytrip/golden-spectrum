"""New orientations of the GS60 matrix. Group and row masks have low bit first."""
import json
from pathlib import Path
from itertools import combinations

# The last switch in the 401-sign panel stays positive.
picks = (104, 377, 305)
special = (*picks, 396, 397, 398, 399)

def pack(bits):
    return sum(bit << j for j, bit in enumerate(bits))

def frame(spec):
    perm=spec['permutation']
    rf,cf=set(spec['row_flips']),set(spec['column_flips'])
    assert sorted(rf)==spec['row_flips'] and sorted(cf)==spec['column_flips']
    assert rf|cf <= set(range(396))
    assert sorted(perm) == list(range(197))
    q, n = 197, 198
    squares = {i*i % q for i in range(1, q)}
    def sign(u, v):
        r, i = divmod(u, n)
        s, j = divmod(v, n)
        g = 0 if i == j else (1 if q in (i, j) or (i-j) % q in squares else -1)
        h = (g + (i == j)) * (-1 if r else 1) if r == s else g - (i == j)
        return -h if r == s == 0 and i < q and perm[i] == j else h
    upper = []
    for i in range(396):
        w = [int((sign(i,j)<0) ^ (i in rf) ^ (j in cf)) for j in range(396)]
        abc = [w[j] for j in picks]
        v = int(sum(abc) >= 2)
        tail = [x+y-v for x, y in combinations(abc, 2)]
        assert set(tail) <= {0, 1}
        upper.append(pack(w+[v]+tail))
    return upper

def construction(root, exponent):
    spec = json.loads((root/f'witness{exponent}.json').read_text())
    top = frame(spec)
    digits = spec['digits']
    return top+lower(digits)

def lower(digits):
    assert len(digits) == 397 and all(0 <= x < 16 for x in digits)
    ns = digits+[digits[i]+digits[j]-digits[396] for i, j in combinations(picks, 2)]
    assert all(0 <= x < 16 for x in ns)
    return [pack((x >> i) & 1 for x in ns) for i in range(4)]

def panels(root):
    result = [[0]+construction(root,e) for e in (832,833)]
    assert all(len(p) == len(set(p)) == 401 and min(p) == 0 and max(p) < 2**400
               for p in result)
    return result

def catalogue(root):
    base = panels(root)
    assert base[0][:397] == base[1][:397]
    first = base[0][:397]
    rows = []
    for line in (root/'digits.txt').read_text().splitlines():
        assert len(line) == 397
        rows.append(first+lower([int(ch,16) for ch in line]))
    assert len(rows) == 832
    return rows+base
