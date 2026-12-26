"""Independent finite checks. Enumerate masks, pair outcomes and the local neighbourhood."""

from itertools import combinations

import numpy as np

from experiment import best, net


def counts(n, q):
    # Buttons 0,...,n-1 on A, then n,...,2n-1 on B.
    # Accumulate signal-mask frequencies in units of 1/(16 choose(n,2)).
    distribution = {}
    for i, j in combinations(range(n), 2):
        u, v = 1 << i, 1 << j
        for left in (0, 1):
            for right in (0, 1):
                even = (u | v) * left + ((u | v) * right << n)
                odd = (u if left else v) + ((u if right else v) << n)
                for f, w in ((even, q), (odd, 4 - q)):
                    distribution[f] = distribution.get(f, 0) + w
    return distribution


def exhaustive(n, q):
    k = 2 * n
    masks = np.arange(1 << k, dtype=np.int64)
    bits = 1 << np.arange(k)
    d = n * (n - 1)
    hits = np.zeros_like(masks)
    sole = np.zeros((len(masks), k), dtype=np.int64)
    patterns = counts(n, q)
    assert sum(patterns.values()) == 8 * d
    for f, w in patterns.items():
        visible = masks & f
        hits += w * (visible != 0)
        for j in range(k):
            if (1 << j) & f:
                sole[:, j] += w * (visible == (1 << j))
    z = 2 * ((masks[:, None] & bits) > 0).astype(np.int64) - 1
    # Independent truth in units of 1/(48D).
    cost = (z > 0).sum(axis=1)
    true = 6 * hits - 16 * (n - 1) * cost
    a = (z[:, :n] > 0).sum(axis=1)
    b = cost - a
    r = ((z[:, :n] > 0) & (z[:, n:] > 0)).sum(axis=1)
    missing = n - cost + r
    assert all(
        net(n, q, tuple(map(int, s))) == v for s, v in zip(zip(a, b, r, missing), true, strict=True)
    )
    assert true.max() == best(n, q)
    # Verify the observed-pivot identity and coefficient formulas, integrally.
    assert np.array_equal(hits @ z, sole.sum(axis=0))
    cross = z.T @ (hits[:, None] * z)
    h = -(sole.T @ z)
    assert np.array_equal(cross[~np.eye(k, dtype=bool)], -h[~np.eye(k, dtype=bool)])
    # From counts / (8D × number of masks) to denominator 128D.
    activated = sole.sum(axis=0)
    assert np.all(16 * activated == len(masks) * (32 - 3 * q) * (n - 1))
    for i, j in combinations(range(k), 2):
        x = (
            (16 - 3 * q) * (n - 1)
            if i % n == j % n
            else (5 * q if i // n == j // n else 16 - 3 * q)
        )
        assert 16 * h[i, j] == len(masks) * x
    # Build the quadratic directly from moments with scale 192D × number of masks.
    np.fill_diagonal(h, 0)
    predicted = (
        24 * (z @ activated) - 32 * (n - 1) * z.sum(1) * len(masks) - 12 * ((z @ h) * z).sum(1)
    )
    m = a + b - n
    delta = a - b
    qform = (
        (32 - 9 * q) * (n - 1) * m
        - (24 + 3 * q) * m * m
        - 12 * (q - 2) * delta * delta
        - (48 - 9 * q) * (n - 2) * (r + missing)
    )
    offsets = predicted - qform * len(masks)
    assert offsets.min() == offsets.max()
    diff = (qform - 4 * true)[(r + missing) == 0]
    assert diff.min() == diff.max()
    # Simultaneously test all possible one- and two-button improvements.
    stable = np.ones(len(masks), dtype=bool)
    for bit in bits:
        stable &= qform >= qform[masks ^ bit]
    single = int(stable.sum())
    for i, j in combinations(bits, 2):
        stable &= qform >= qform[masks ^ i ^ j]
    assert np.array_equal(stable, true == true.max())
    return [n, q, len(masks), len(patterns), single, int(stable.sum())]


def main():
    rows = [exhaustive(n, q) for n in range(4, 9) for q in (1, 2, 3)]
    print("Checked", sum(r[2] for r in rows), "mask and mixture cases.")
    return rows


if __name__ == "__main__":
    print(main())
