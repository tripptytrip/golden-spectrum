"""A family for arbitrary length. Binary column order is a,b,c,v,r,s,p0,
then repeated triples x_i,y_i,p_{i+1}, three pair digits and the common sign.
All positions are indexed from zero.
"""

from collections import Counter
from corners64 import bits, legal, missing, profile, seven, weights


def mask(I):
    return sum(1 << j for j in I)


def frame(E):
    assert E >= 0
    M = 7 + 3 * E
    # Every row introduces one new variable with coefficient one.
    supports = [(4, 0), (4, 1), (4, 2), (4, 0, 1, 2, 3), (4, 5), (5, 6)]
    k = [-1, -1, -1, 2, 1, -1, 1]
    negative = [5]
    for i in range(E):
        p = 6 + 3 * i
        negative.extend((p + 1, p + 2))
        supports.extend([(p, p + 1), (p, p + 2), (*negative, p + 3)])
        k.extend([-(3**i), -(3**i), 3 ** (i + 1)])
    used = {4}
    fixed = [0]
    for row in supports:
        assert (
            len(set(row)) == len(row) and row[-1] not in used and set(row[:-1]) <= used
        )
        used.add(row[-1])
        assert sum(k[j] for j in row) == 0
        a, b, c, v = (int(i in row) for i in range(4))
        assert v == int(a + b + c >= 2)
        tail = seven((a, b, c, v))[4:]
        fixed.append(mask(row) + mask(M + j for j, d in enumerate(tail) if d))
    assert len(used) == M and len(k) == M and len(fixed) == M
    return fixed, k


def addition(E, q):
    h = missing(q)
    assert -3 <= h <= 18
    d = list(q) + [min(15, max(0, h)), max(-h, 0), max(h - 15, 0)] + [0] * (3 * E)
    d[6 + 3 * E] += 1
    for i in range(E):
        d[7 + 3 * i] = 2
    assert min(d) >= 0 and max(d) <= 15
    extra = bits(d + list(seven(q)[4:]))
    return [mask(j for j, t in enumerate(row) if t) for row in extra]


def at(E, q, e):
    assert 0 <= e <= E
    top, _ = frame(E)
    rows = addition(E, q)
    rows[1] ^= mask(7 + 3 * i for i in range(e))
    return top + rows


def check(E=130):
    top, k = frame(E)
    n = 11 + 3 * E
    special = (0, 1, 2, 3, n - 4, n - 3, n - 2)
    frozen = mask(special)
    extra = set()
    keys = set()
    totals = Counter()
    for q in legal():
        w = weights(q)
        assert tuple(abs(x) for x in w) == (1, 2, 4, 8)
        rows = addition(E, q)
        assert max(rows) < 2 ** (n - 1)
        assert tuple(
            sum(((r >> j) & 1) << i for i, r in enumerate(rows)) for j in special
        ) == seven(q)
        # Evaluate the first sum directly. Update it for each actual bit flip.
        value = sum(
            t * sum(((r >> j) & 1) << i for i, r in enumerate(rows))
            for j, t in enumerate(k)
        )
        assert value == 1
        for e in range(E + 1):
            assert value == 3**e
            keys.add(tuple(sorted(rows)))
            extra.update(rows)
            totals[profile(q)] += 1
            if e < E:
                bit = 7 + 3 * e
                assert not (1 << bit) & frozen and (rows[1] >> bit) & 1
                rows[1] ^= 1 << bit
                value -= 2 * k[bit]
    assert sum(totals.values()) == len(keys) == 912 * (E + 1)
    assert not extra.intersection(top) and len(set(top)) == n - 4
    print(
        "Switches",
        n,
        "fixed groups",
        len(top),
        "profiles",
        len(totals),
        "paths",
        912,
        "panels",
        len(keys),
    )
    print("Single sign changes", 912 * E, "different added groups", len(extra))
    return set(top) | extra


if __name__ == "__main__":
    check(0)
    check(3)
    check()
