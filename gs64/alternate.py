"""The second place-value system. No GS62 fixed rows or target are imposed."""

from collections import Counter, defaultdict
from itertools import product, permutations
from corners64 import seven, missing, minor, residual

beta = (4, 6, 7, 8)
D = {sum(x * y for x, y in zip(bits, beta)): bits for bits in product((0, 1), repeat=4)}


def check():
    assert len(D) == 16
    counts = Counter(4 * x + 6 * y + 8 * z for x, y, z in product((-1, 0, 1), repeat=3))
    assert [counts[x] for x in range(0, 19, 2)] == [1, 3, 2, 2, 1, 2, 1, 1, 0, 1]
    changes = defaultdict(list)
    for x in sorted(D):
        if x - 2 in D:
            changes[tuple(a - b for a, b in zip(D[x], D[x - 2]))].append(x)
    assert len(changes) == 3
    print("Three ways to change by two", dict(changes))
    hits = []
    for triple in product(*changes.values()):
        if len({x % 2 for x in triple}) > 1:
            continue
        L = sum(triple) - 27
        if L - 2 in D:
            hits.append((L, tuple(sorted(triple))))
    assert hits == [(9, (10, 12, 14))]
    print("Allowed offset and three digits", hits[0])
    signed = Counter()
    samples = []
    observed = 0
    for q in product(sorted(D), repeat=4):
        values = seven(q)
        if not all(x in D for x in values):
            continue
        observed += 1
        rows = [residual(r) for r in zip(*(D[x] for x in values))]
        w = tuple((-1) ** i * minor(*(rows[:i] + rows[i + 1 :])) for i in range(4))
        if not any(w):
            continue
        assert tuple(map(abs, w)) == beta
        a, b, c, v = q
        t = (a + b + c - v - 25, a - v, b - v, c - v)
        signed[missing(q), t] += 1
        samples.append((q, w, t))
    expected = Counter(
        (h, tuple(s * x for x in t))
        for h, s in ((16, 1), (9, -1))
        for t in permutations((-2, 1, 3, 5))
    )
    assert signed == expected and observed == 12440
    print(
        "In range",
        observed,
        "full rank",
        len(samples),
        "missing values",
        sorted(Counter(h for h, t in signed).items()),
    )
    print("Example", next(row for row in samples if row[0] == (8, 10, 12, 7)))
    return samples


if __name__ == "__main__":
    check()
