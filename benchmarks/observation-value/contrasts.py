"""Test the observation rule adapted to complementary decisions using exact rationals."""

from fractions import Fraction as F

from exact import common, law


def walsh(values):
    w = list(values)
    i = 1
    while i < len(w):
        for a in range(0, len(w), 2 * i):
            for b in range(a, a + i):
                w[b], w[b + i] = w[b] + w[b + i], w[b] - w[b + i]
        i *= 2
    return [F(x, len(w)) for x in w]


def read(n, dist):
    all_masks = (1 << n) - 1
    hits = []
    signals = [[] for _ in range(n)]
    for x in range(1 << n):
        pick = (x << n) | (all_masks ^ x)
        counts = {}
        for f, p in dist.items():
            y = f & pick
            counts[y] = counts.get(y, 0) + p
        hits.append(1 - counts.get(0, 0))
        for i in range(n):
            signals[i].append(counts.get((1 << i) if not x >> i & 1 else (1 << (i + n)), 0))
    scores = walsh(hits)
    for i, sig in enumerate(signals):
        observed = walsh(sig)
        assert all(observed[s] == scores[s] for s in range(1 << n) if s >> i & 1)
        for x in range(1 << n):
            y = x ^ (1 << i)
            assert hits[x] - hits[y] == sig[x] - sig[y]
    assert all(
        hits[x] == sum(a * (-1) ** ((s & x).bit_count()) for s, a in enumerate(scores))
        for x in range(1 << n)
    )
    return scores, hits


def parity_example(n):
    # Empty with probability 1-2/n. Otherwise every link fires on exactly one side.
    # Each direction vector with an even number of negative signs has equal mass.
    assert n % 2 == 0
    all_bits = (1 << n) - 1
    outcomes = {0: F(n - 2, n)}
    for x in range(1 << n):
        if x.bit_count() % 2 == 0:
            outcomes[(x << n) | (all_bits ^ x)] = F(2, n * (1 << (n - 1)))
    assert sum(outcomes.values()) == 1
    return outcomes


def check():
    rows = []
    for p in (F(4, 7), F(7, 12), F(16, 27), F(2, 3)):
        dist = law(3, 3, p)
        w, h = read(3, dist)
        delta = h[1] - h[0]
        raw = common(dist, 0, 1, True) - common(dist, 0, 4, True)
        assert -4 * w[3] == delta
        rows.append(
            dict(
                p=str(p),
                actual=str(delta),
                independent_press_fit=str(8 * raw),
                complement_fit=str(-4 * w[3]),
            )
        )
    orders = []
    for n in (2, 4, 6, 8, 10):
        w, h = read(n, parity_example(n))
        assert all(v == 0 for v in w[1:-1]) and w[-1] == -F(2, n * 2**n)
        orders.append(
            dict(n=n, first_nonconstant=n, coefficient=str(w[-1]), gain=str(max(h) - min(h)))
        )
    # Basis check, allowing nonexchangeable laws too. Linearity then covers mixtures.
    checked = 0
    for n in range(1, 6):
        for f in range(1 << (2 * n)):
            read(n, {f: F(1)})
            checked += 1
    return dict(three=rows, orders=orders, basis_patterns=checked)


if __name__ == "__main__":
    print(check())
