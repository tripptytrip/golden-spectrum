"""Check the remaining scalar problem and enumerate the sign corners directly."""

from itertools import combinations, product, permutations
from math import gcd
from pathlib import Path
from collections import Counter
from corners import candidate_sets, A, B, P
from design import special
from quadratic import dot


def direct(k):
    # Pick one representative per row sign, regardless of residual.
    bits = [(0,) + b for b in product((0, 1), repeat=6)]
    Z = [(e - b + v, f - c + v, g - b - c + v) for a, b, c, v, e, f, g in bits]

    def volume(a, b, c):
        return sum(a[i] * (b[i - 2] * c[i - 1] - b[i - 1] * c[i - 2]) for i in range(3))

    vol = {
        (i, j, l): volume(Z[i], Z[j], Z[l]) for i, j, l in combinations(range(64), 3)
    }
    free = [n for j, n in enumerate(k) if j not in special] + [-sum(k)]
    plus = sum(max(0, n) for n in free)
    minus = sum(max(0, -n) for n in free)
    shift = [dot(b[:4], [k[j] for j in special[:4]]) for b in bits]
    target = 3**834
    seen = Counter()
    for i, j, l, m in combinations(range(64), 4):
        w = (vol[j, l, m], -vol[i, l, m], vol[i, j, m], -vol[i, j, l])
        if sum(map(abs, w)) < 19 or target % gcd(*w):
            continue
        for sign in (-1, 1):
            coeff = [sign * r for r in w]
            cap = sum(
                r * (shift[t] + (plus if r > 0 else -minus))
                for r, t in zip(coeff, (i, j, l, m))
            )
            if cap < target:
                continue
            scale = gcd(*w)
            d = tuple(
                sum(r * (x if r > 0 else x - 1) for r, x in zip(coeff, col)) // scale
                for col in zip(bits[i], bits[j], bits[l], bits[m])
            )
            seen[tuple(sorted(map(abs, w))), d] += 1
    return seen


def targets(k, cases):
    ks = [k[j] for j in special[:4]]
    free = [n for j, n in enumerate(k) if j not in special] + [-sum(k)]
    assert len(free) == 394 and all(free)
    weights = {dot(A, b): b for b in product(range(2), repeat=4)}
    assert len(weights) == 16
    print("Alphabet", *sorted(weights))
    print(
        "Coefficients", len(free), "distinct absolute values", len(set(map(abs, free)))
    )
    rows = set()
    for t in permutations((-2, 1, 3, 5)):
        u = tuple(dot(c, t) for c in zip(*P))
        d = tuple((x + 25) // 2 for x in u)
        assert all(2 * x - 25 == y and x in weights for x, y in zip(d, u))
        assert (A, d) in cases and len(cases[A, d]) == 1
        (pat,) = cases[A, d]
        assert [weights[x] for x in d] == list(zip(*(v for w, v in pat)))
        num = 25 * sum(map(abs, free)) + dot(ks, u[:4]) - 2 * 3**834
        assert num > 0 and num % 2 == 0
        rows.add((num // 2, t, d))
    assert len({x for x, t, d in rows}) == 24
    print("Distinct positive targets", len(rows))
    print(
        "From smallest to largest. Each line gives fixed weights, seven digits and target."
    )
    for n, t, d in sorted(rows):
        print(*t, " |", *d, " |", n)


if __name__ == "__main__":
    k = list(map(int, Path("inputs/cofactors.txt").read_text().split()))
    cases = candidate_sets(k)
    assert direct(k) == Counter({case: len(group) for case, group in cases.items()})
    print("Direct check from all 635376 choices of four row patterns agrees")
    targets(k, cases)
