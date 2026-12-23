"""Exact hyperplane enumeration in dimension seven, without numerical rank tests."""

from itertools import combinations_with_replacement, combinations, product
from math import gcd
from collections import Counter

FULL = tuple(range(1, 9))
HALF = tuple(product((-1, 1), repeat=4))


def rank(rows, p=17):
    pivots = {}
    for row in rows:
        x = list(row)
        for i, y in pivots.items():
            if x[i]:
                x = [(a - x[i] * b) % p for a, b in zip(x, y)]
        j = next((i for i, a in enumerate(x) if a % p), None)
        if j is not None:
            inv = pow(x[j], -1, p)
            pivots[j] = [a * inv % p for a in x]
    return len(pivots)


def cuts(profile):
    a, b, c, d, e, f, g, h = profile
    left = {}
    for s in HALF:
        v = a * s[0] + b * s[1] + c * s[2] + d * s[3]
        left.setdefault(v, []).append(s)
    return [
        s + t
        for t in HALF[1::2]
        for s in left.get(-e * t[0] - f * t[1] - g * t[2] - h, [])
    ]


def project(cuts, core):
    return {tuple(c[i - 1] * c[core[0] - 1] for i in core) for c in cuts}


def splits():
    lines = cuts(FULL)
    assert len(lines) == rank(lines) == 7
    for bottom in combinations(FULL, 4):
        core = tuple(i for i in FULL if i not in bottom)
        visible = project(lines, core)
        if len(visible) != 7:
            continue
        (missing,) = {x for x in HALF if x[0] == 1} - visible
        assert rank([list(x) for x in visible]) == 4
        weights = tuple(i * sign for i, sign in zip(core, missing))
        sums = [
            sum(i for i, b in zip(bottom, bits) if b)
            for bits in product(range(2), repeat=4)
        ]
        yield bottom, weights, len(set(sums))


def census():
    # For a 7 by 7 sign determinant, 64 divides it and the bound is <15*64.
    assert 7**7 < (15 * 64) ** 2
    tested = 0
    answer = {}
    for c in combinations_with_replacement(range(15), 8):
        tested += 1
        if sum(c) % 2 or gcd(*c) != 1:
            continue
        lines = cuts(c)
        if len(lines) >= 7 and rank(lines) == 7:
            answer[c] = len(lines)
    assert tested == 319770 and len(answer) == 143
    assert [c for c in answer if sum(c) >= 36] == [FULL] and answer[FULL] == 7
    print("Sorted tuples", tested, "primitive profiles", len(answer))
    print("Totals and counts", sorted(Counter(map(sum, answer)).items()))
    print(
        "Balanced blocks",
        [tuple(i for i, b in enumerate(x, 1) if b == 1) for x in cuts(FULL)],
    )
    choices = list(splits())
    print("Legal choices", len(choices))
    for bottom, core, count in choices:
        print("added", bottom, "fixed", core, "distinct sums", count)
    assert len(choices) == 12
    assert [b for b, t, n in choices if n == 16 and sum(b) == 15] == [(1, 2, 4, 8)]
    assert [b for b, t, n in choices if sum(b) >= 25] == [(4, 6, 7, 8)]
    return answer


if __name__ == "__main__":
    census()
