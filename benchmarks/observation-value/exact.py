"""Exact finite experiments for observation and value. Standard library only."""

import json
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, gcd


def patterns(k):
    # Returns weighted masks for the even and odd mechanisms.
    v = [1 << j for j in range(k)]
    pairs = [a | b for a, b in combinations(v, 2)]
    return [(0, len(pairs))] + [(m, 1) for m in pairs], [(m, 1) for m in v]


def law(n, k, p):
    """Fresh uniform k-set per trial, same mechanism and support on the two specimens."""
    result = Counter()
    for support in combinations(range(n), k):

        def embed(m):
            return sum(1 << j for i, j in enumerate(support) if m & (1 << i))

        for rate, dist in zip((p, 1 - p), patterns(k), strict=True):
            norm = comb(n, k) * sum(w for _, w in dist) ** 2
            for (a, u), (b, v) in product(dist, repeat=2):
                result[embed(a) | (embed(b) << n)] += rate * u * v / norm
    assert sum(result.values()) == 1
    return result


def flip(mask, n, subset):
    diff = (mask ^ (mask >> n)) & subset
    return mask ^ diff ^ (diff << n)


def tv(dist, n, subset):
    return sum(abs(dist[f] - dist[flip(f, n, subset)]) for f in range(1 << (2 * n))) / 2


def common(dist, i, j, weight=False):
    return sum(
        (v / (1 << mask.bit_count()) if weight else v)
        for mask, v in dist.items()
        if (mask >> i) & 1 and (mask >> j) & 1
    )


def hit(dist, button):
    return sum((p for mask, p in dist.items() if mask & button), F(0))


def exact_controls():
    result = []
    for k in (2, 3):
        for p in (F(1, 4), F(1, 2), F(4, 7), F(7, 12), F(16, 27), F(2, 3), F(3, 4)):
            r = law(k, k, p)
            gap = hit(r, ((1 << k) - 2) | (1 << k)) - hit(r, (1 << k) - 1)
            joint = common(r, 0, 1) - common(r, 0, k + 1)
            h = common(r, 0, 1, True) - common(r, 0, k + 1, True)
            distance = tv(r, k, 1)

            # Check the actual sole-hit estimator by enumerating all fair press masks.
            def moment(j):
                return sum(
                    v * (1 - 2 * ((a >> j) & 1))
                    for a in range(1 << (2 * k))
                    for f, v in r.items()
                    if a & f == 1
                ) / (1 << (2 * k))

            assert h == moment(1) - moment(k + 1)
            if k == 2:
                assert gap == joint == 4 * h == (2 * p - 1) / 4 and distance == 2 * abs(gap)
            else:
                assert (
                    gap == (7 * p - 4) / 18
                    and joint == (3 * p - 2) / 18
                    and h == (27 * p - 16) / 576
                )
                assert distance > 0
            # A uniformly random specimen division makes each complement equally likely.
            scores = [hit(r, x | ((((1 << k) - 1) ^ x) << k)) for x in range(1 << k)]
            value = max(scores) - sum(scores) / len(scores)
            result.append(
                dict(
                    links=k,
                    p=str(p),
                    split_gain=str(gap),
                    joint=str(joint),
                    sole_interaction=str(h),
                    total_variation=str(distance),
                    perfect_value_complement=str(value),
                )
            )
    return result


def mask_sweep(n):
    dist = law(n, 3, F(4, 7))
    # Use an integer denominator for every two-specimen outcome.
    scale = 63 * comb(n, 3)
    pop = 1 << (2 * n)
    mass = [0] * pop
    for k, v in dist.items():
        assert (v * scale).denominator == 1
        mass[k] = int(v * scale)
    raw = mass.copy()
    # Subset sums give the probability of a miss for every possible reading set.
    for i in range(2 * n):
        b = 1 << i
        for m in range(pop):
            if m & b:
                mass[m] += mass[m ^ b]
    full = pop - 1
    first = (1 << n) - 1
    target = 8 * scale * 3 * n // 21
    winners = 0
    for a in range(pop):
        misses = mass[full ^ a]
        score = (scale - misses) * 3 * n - a.bit_count() * scale
        desired = a.bit_count() == 3 if n == 3 else (a & first) ^ (a >> n) == first
        assert score <= target and (score == target) == desired
        winners += int(score == target)
        # Compute an independent direct answer at the smallest size.
        if n == 3:
            assert F(score, scale * 3 * n) == hit(dist, a) - F(a.bit_count(), 3 * n)
    # Möbius inversion must recover the full law from all miss probabilities.
    for i in range(2 * n):
        b = 1 << i
        for m in range(pop):
            if m & b:
                mass[m] -= mass[m ^ b]
    assert mass == raw
    assert winners == (20 if n == 3 else 1 << n)
    assert common(dist, 0, 1) - common(dist, 0, n + 1) == -F(2, 21 * n * (n - 1))
    assert all(sum(v for m, v in dist.items() if m >> i & 1) == F(1, n) for i in range(2 * n))
    return dict(n=n, masks=pop, optimal=winners, score=str(F(target, scale * 3 * n)))


def rank(vectors):
    """Integer elimination with content removal."""
    basis = {}
    for v in vectors:
        while any(v):
            i = next(i for i, x in enumerate(v) if x)
            if i not in basis:
                basis[i] = v
                break
            a = basis[i]
            v = [a[i] * x - v[i] * y for x, y in zip(v, a, strict=True)]
            scale = gcd(*v)
            if scale > 1:
                v = [x // scale for x in v]
    return len(basis)


def orbit_ranks(n, max_active):
    first = (1 << n) - 1
    # A basis for orientation-dependent changes of globally swap-symmetric laws.
    # Difference between each oriented pattern (plus its global exchange)
    # and one baseline pattern in the same orbit of independent link swaps.
    rows = []
    full = []
    choices = [x | ((first ^ x) << n) for x in range(first + 1)]
    for pattern in product(range(3), repeat=n):
        if sum(v != 0 for v in pattern) > max_active:
            continue
        both = sum(1 << i for i, x in enumerate(pattern) if x == 2)
        d = sum(1 << i for i, x in enumerate(pattern) if x == 1)
        if d.bit_count() < 2:
            continue
        base = both | (both << n) | d
        # One representative from each global exchange pair.
        for w in range(1, first + 1):
            if (w & ~d) or w & (d & -d):
                continue
            fs = (flip(base, n, w), flip(base, n, w ^ d), base, flip(base, n, d))

            def response(m):
                return [int((f & m) == 0) for f in fs]

            def contrast(m):
                a, b, c, e = response(m)
                return a + b - c - e

            rows.append([contrast(m) for m in choices])
            if n <= 4:
                full.append([contrast(m) for m in range(1 << (2 * n))])
    dim = rank(rows)
    assert dim == (comb(n, 2) if max_active == 2 else 2 ** (n - 1) - 1)
    assert len(rows) == (comb(n, 2) if max_active == 2 else (4**n + 2**n) // 2 - 3**n)
    if full:
        assert rank(full) == len(rows)
    return dict(
        n=n,
        max_active=max_active,
        variable=len(rows),
        seen_by_splits=dim,
        invisible=len(rows) - dim,
    )


def rank_table():
    out = []
    for n in range(2, 7):
        for active in sorted({2, n}):
            r = orbit_ranks(n, active)
            out.append(r)
    return out


def tables():
    return dict(
        controls=exact_controls(), sweep=[mask_sweep(n) for n in range(3, 9)], ranks=rank_table()
    )


if __name__ == "__main__":
    print(json.dumps(tables(), indent=1))
