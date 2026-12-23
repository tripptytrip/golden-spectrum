"""Integer certificate excluding the entire (6,6,6,9) case for GS62."""

import json
from math import isqrt
from pathlib import Path
from design import construction, picks


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def certify(H):
    # Build an integer lower triangular L with T H - L L^T strictly
    # diagonally dominant and positive on the diagonal. No square roots
    # of reals, floating point or assumptions about rounding are used.
    T = 10**12
    gap = 10**16
    L = []
    margins = [0] * len(H)
    for i, row in enumerate(H):
        l = []
        for j, earlier in enumerate(L):
            assert row[j] == H[j][i]
            a = T * row[j] - sum(x * y for x, y in zip(l, earlier))
            entry, remainder = divmod(a, earlier[j])
            l.append(entry)
            margins[i] -= remainder
            margins[j] -= remainder
        a = T * row[i] - dot(l, l)
        b = isqrt(a - gap)
        assert b > 0
        margins[i] += a - b * b
        L.append(l + [b])
    assert min(margins) > 0
    print("Order", len(H), "smallest integer diagonal surplus", min(margins))


def inequality(root, k, strings):
    assert len(strings) == 8 and k[-1] < 0
    for a, b, c, v, *tail in strings:
        assert {a, b, c} <= {4, 5}
        assert 2 * v >= a + b + c - 6
    cert = json.loads((root / "inequality.json").read_text())
    F, p, g, b, r, h = (cert[t] for t in ("unit", "price", "g", "box", "plus", "minus"))
    assert len(b) == 397 and len(g) == len(r) == len(h) == 396
    assert all(type(t) is int for t in [F, p] + g + b + r + h)
    assert F == 10**10 and min([p] + b + r + h) > 0
    x = json.loads((root / "witness833.json").read_text())["digits"]
    assert dot(x, k) == 3**833
    # Variables are z = y - g and the anchor s. Each column of A maps
    # them to an ordinary digit, a picked digit or the anchor itself.
    W = construction(root, 833)[:396]
    A = [[(row >> j) & 1 for j in range(396)] + [0] for row in W] + [[1] * 397]
    a = [dot(v, g + [0]) + t for v, t in zip(zip(*A), x[:396] + [0], strict=True)]
    lo = [4 if j in picks else 0 for j in range(397)]
    hi = [5 if j in picks else 9 for j in range(397)]
    P = sum(max(0, k[j]) for j in range(396) if j not in picks)
    assert P > 0
    # Round the coefficients of nonnegative variables upwards and
    # the subtracted target downwards. Thus G below is an upper bound.
    two = [2 * k[j] + (k[-1] if j in picks else 0) for j in range(396)] + [-2 * sum(k)]
    price = [-((-p * t) // (2 * P)) for t in two]
    target = (p * (3**833 + 3 * k[-1])) // P
    # -2*(G+180F) is the homogeneous quadratic form on (z,s,1).
    const = (
        dot(price, a)
        - target
        + sum(w * (t - l) * (u - t) for w, t, l, u in zip(b, a, lo, hi))
    )
    linear = [q + w * (l + u - 2 * t) for q, w, t, l, u in zip(price, b, a, lo, hi)]
    v = [dot(row, linear) + j for row, j in zip(A, [x - y for x, y in zip(r, h)] + [0])]
    active = [[j for j, x in enumerate(row) if x] for row in A]
    H = []
    for i, cols in enumerate(active):
        row = [2 * sum(b[j] for j in cols if arow[j]) for arow in A]
        if i < 396:
            row[i] -= 2 * (r[i] + h[i])
        H.append(row + [-v[i]])
    H.append([-x for x in v] + [-2 * (const + 180 * F)])
    certify(H)
    print("All eight lists with weights 6 6 6 9 excluded. Margin exceeds 180.")


if __name__ == "__main__":
    from corners import candidate_sets, B

    root = Path("inputs")
    k = list(map(int, (root / "cofactors.txt").read_text().split()))
    inequality(root, k, [d for p, d in candidate_sets(k) if p == B])
