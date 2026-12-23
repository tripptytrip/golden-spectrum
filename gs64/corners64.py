"""Seven four-bit digits and their unobserved affine extension."""

from collections import Counter
from itertools import combinations, product


def seven(q):
    a, b, c, v = q
    return q + (a + b - v, a + c - v, b + c - v)


def missing(q):
    a, b, c, v = q
    return a + b + c - 2 * v


def relation(q):
    a, b, c, v = q
    return a + b + c - v - 15, a - v, b - v, c - v


def profile(q):
    return tuple(sorted(map(abs, relation(q))))


def bits(d):
    return tuple(tuple((x >> i) & 1 for x in d) for i in range(4))


def residual(row):
    a, b, c, v, p, r, s = row
    return (p - a - b + v, r - a - c + v, s - b - c + v)


def minor(x, y, z):
    return sum(
        x[i] * (y[(i + 1) % 3] * z[(i + 2) % 3] - y[(i + 2) % 3] * z[(i + 1) % 3])
        for i in range(3)
    )


def weights(q):
    rows = list(map(residual, bits(seven(q))))
    return tuple((-1) ** i * minor(*(rows[:i] + rows[i + 1 :])) for i in range(4))


def legal():
    for q in product(range(16), repeat=4):
        d = seven(q)
        if min(d) >= 0 and max(d) <= 15 and weights(q)[0]:
            yield q


def convention(t):
    return tuple(sorted(t if sum(t) > 0 else tuple(-x for x in t)))


def check():
    count = 0
    profiles, orbits, values = Counter(), Counter(), Counter()
    for q in product(range(16), repeat=4):
        d = seven(q)
        if min(d) < 0 or max(d) > 15:
            continue
        count += 1
        w = weights(q)
        assert w == tuple(w[0] * r for r in (1, 2, 4, 8))
        if w[0] == 0:
            continue
        assert abs(w[0]) == 1
        h = missing(q)
        t = relation(q)
        assert sum(t) == 2 * h - 15 and len(set(t)) == 4 and all(v % 4 for v in t)
        # All 14 oriented subset values are the digits and their complements.
        vals = [sum(s) + 15 - h for k in (1, 2, 3) for s in combinations(t, k)]
        assert sorted(vals) == sorted(d + tuple(15 - x for x in d))
        assert -3 <= h <= 18
        extreme = h in (-3, 18)
        assert (
            extreme
            == (profile(q) == (3, 5, 6, 7))
            == (len(set(map(abs, t + (1, 2, 4, 8)))) == 8)
        )
        orbits[convention(t)] += 1
        values[h] += 1
        profiles[profile(q)] += 1
    assert count == 24704 and len(orbits) == 19 and set(orbits.values()) == {48}
    assert values[-3] == values[18] == 24 and len(profiles) == 9
    assert sum(profiles.values()) == 912
    print(
        "In range",
        count,
        "full rank",
        sum(profiles.values()),
        "signed classes",
        len(orbits),
        "profiles",
        len(profiles),
    )
    print("Fixed absolute coefficients and counts", sorted(profiles.items()))
    print("Missing digit and counts", sorted(values.items()))
    return profiles


if __name__ == "__main__":
    check()
