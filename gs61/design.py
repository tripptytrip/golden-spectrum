"""Three group panels. Group and row masks have low bit first."""
import json
from pathlib import Path
from itertools import combinations

# The last switch in the 401-sign panel stays positive.
picks = (104, 377, 305)
special = (*picks, 396, 397, 398, 399)

def pack(bits):
    return sum(bit << j for j, bit in enumerate(bits))

def controls():
    p = 107
    squares = {i*i % p for i in range(1, p)}
    A = [sum(1 << ((i+s) % p) for s in squares) for i in range(p)]
    assert all((x & y).bit_count() == 26+27*(i == j)
               for i, x in enumerate(A) for j, y in enumerate(A))
    def block(r):
        top = [(1 << i) | ((u & ((1 << r)-1)) << p) for i, u in enumerate(A)]
        low = [pack((x >> i) & 1 for x in A) | (1 << (p+r)) |
               ((1 << (p+i+1)) if i+1 < r else 0) for i in range(r+1)]
        return top+low
    rows = block(106)+[x << 214 for x in block(78)]
    split = [0]+rows
    rows[212] |= 1 << (214+p)
    linked = [0]+rows
    assert len(set(split) & set(linked)) == 400
    return split, linked

def frame(perm):
    assert sorted(perm) == list(range(197))
    q, n = 197, 198
    squares = {i*i % q for i in range(1, q)}
    def sign(u, v):
        r, i = divmod(u, n)
        s, j = divmod(v, n)
        g = 0 if i == j else (1 if q in (i, j) or (i-j) % q in squares else -1)
        h = (g + (i == j)) * (-1 if r else 1) if r == s else g - (i == j)
        return -h if r == s == 0 and i < q and perm[i] == j else h
    first = [sign(0, j) for j in range(396)]
    upper = []
    for i in range(396):
        w = [int(i == 0 or sign(i, j) != first[j]) for j in range(396)]
        abc = [w[j] for j in picks]
        v = int(sum(abc) >= 2)
        tail = [x+y-v for x, y in combinations(abc, 2)]
        assert set(tail) <= {0, 1}
        upper.append(pack(w+[v]+tail))
    return upper

def construction(root):
    spec = json.loads((root/'witness.json').read_text())
    top = frame(spec['permutation'])
    digits = spec['digits']
    assert len(digits) == 397 and all(0 <= x < 16 for x in digits)
    ns = digits+[digits[i]+digits[j]-digits[396] for i, j in combinations(picks, 2)]
    assert [ns[j] for j in special] == [9, 10, 7, 4, 15, 12, 13]
    return top+[pack((x >> i) & 1 for x in ns) for i in range(4)]

def panels(root):
    result = [*controls(), [0]+construction(root)]
    assert all(len(p) == len(set(p)) == 401 and min(p) == 0 and max(p) < 2**400
               for p in result)
    return result
