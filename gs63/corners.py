"""Enumerate the 834 candidates on the seven distinguished switches."""

from collections import defaultdict, Counter
from itertools import product, combinations, permutations
from math import gcd
from pathlib import Path

from certificate import check, z, det, weights, corner
from design import special, catalogue
from recognize import relation
from profiles import FULL, rank
from quadratic import dot, inequality

A = (4, 6, 7, 8)
B = (6, 6, 6, 9)
PLUS = tuple(product((0, 1), repeat=7))
core = [b for b in PLUS if z(*b) == (0, 0, 0) and sum(b[:3]) % 2 == 0]
core.sort(key=lambda b: (sum(b), b.index(0)))
P = [tuple(1 - 2 * i for i in row) for row in core]
assert len(P) == 4 and rank(P) == 4


def local(bits):
    return relation(P + [tuple(1 - 2 * i for i in row) for row in bits])


def examples(root):
    print("Core rows", ["".join("+-"[x] for x in b) for b in core])
    hist = Counter()
    for e, panel in enumerate(catalogue(root)):
        rows = [corner(x) for x in panel[-4:]]
        c, scale = local(rows)
        if c[-1] < 0:
            c = tuple(-x for x in c)
        assert c[4:] == (1, 2, 4, 8) and scale == 1
        hist[tuple(sorted(map(abs, c)))] += 1
        if e in (545, 832, 833):
            print("Depth", e, "oriented coefficients", c)
    assert hist[FULL] == 2 and len(hist) == 9


def candidate_sets(k):
    target = 3**834
    P0 = sum(max(0, k[j]) for j in range(396) if j not in special)
    S = max(sum(max(0, x) for x in k), sum(max(0, -x) for x in k))
    assert 18 * S < target and 32 * S < 2 * target and sum(k) > 0
    rows = defaultdict(list)
    for bits in PLUS:
        rows[z(*bits)].append(bits)
    reps = sorted(r for r in rows if r > (0, 0, 0))
    assert len(reps) == 29 and max(abs(det(*t)) for t in combinations(reps, 3)) == 9
    cases = defaultdict(set)
    totals = Counter()
    for quad in combinations(reps, 4):
        w = weights(quad)
        scale = gcd(*w)
        total = sum(map(abs, w))
        totals[total] += 1
        if total < 19 or target % scale:
            continue
        assert min(map(abs, w)) > 0
        profile = tuple(sorted(map(abs, w)))
        for sign in (1, -1):
            choices = [
                rows[r if sign * y > 0 else tuple(-a for a in r)]
                for y, r in zip(w, quad)
            ]
            for bits in product(*choices):
                vals = tuple(abs(x) // scale for x in w)
                d = tuple(dot(vals, col) for col in zip(*bits))
                cap = sum(vals) * P0 + dot([k[j] for j in special[:4]], d[:4])
                if cap * scale >= target:
                    cases[profile, d].add(tuple(sorted(zip(vals, bits))))
    assert sum(totals.values()) == 23751 and max(totals) == 32
    assert {p for p, d in cases} == {A, B}
    print(
        "Residual choices",
        sum(totals.values()),
        "weighted lists",
        len(cases),
        "arrangements",
        sum(map(len, cases.values())),
    )
    return cases


def classify(cases, k):
    top = defaultdict(Counter)
    strings = []
    for (p, d), patterns in sorted(cases.items()):
        assert len(patterns) == (1 if p == A else 2)
        signs = set()
        for pattern in sorted(patterns):
            vals, bits = zip(*pattern)
            c, g = local(bits)
            if c[-1] < 0:
                c = tuple(-x for x in c)
            assert vals == c[4:] and g == gcd(*p)
            assert tuple(sorted(map(abs, c))) == (
                FULL if p == A else (0, 1, 1, 1, 2, 2, 2, 3)
            )
            top[p][c[:4]] += 1
            signs.add(sum(c[:4]))
            Z = [z(*r) for r in bits]
            assert rank(Z, 3) == (3 if p == A else 2)
        if p == B:
            (s,) = signs
            assert abs(s) == 3
            strings.append(d)
        print("A" if p == A else "B", *d, "oriented fixed weights", *c[:4])
    assert top[A] == Counter(permutations((-2, 1, 3, 5)))
    assert top[B] == Counter(
        {v: 2 for s in (-1, 1) for v in permutations((0, s, s, s))}
    )
    assert len(strings) == 8
    return strings


if __name__ == "__main__":
    root = Path("inputs")
    k = check(root)
    examples(root)
    cases = candidate_sets(k)
    strings = classify(cases, k)
    inequality(root, k, strings)
    print("Open weighted lists", len(cases) - len(strings))
