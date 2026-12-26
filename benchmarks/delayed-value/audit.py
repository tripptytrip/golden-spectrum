"""Independent finite checks. Integrate over all button outcomes before planning."""

from fractions import Fraction as F
from itertools import combinations
from math import comb

import numpy as np

from evaluate import optimum
from tasks import layouts


def words(n, h, family, seed=0):
    # Count the signed target imbalance on *complete* outcomes, without
    # generating cells from conditional two-button means.
    sets = list(combinations(range(n), h))
    m = comb(n - 1, h - 1)
    r = 2 * m
    if seed:
        assert h == 2
        rng = np.random.default_rng(seed)
        root = int(rng.integers(n))
        code = np.stack([rng.permutation(r) for _ in range(n)])
        if family == "partial":
            special = rng.integers(m, size=n)
    else:
        root = 0
        code = np.tile(np.arange(r), (n, 1))
    shape = (r,) * n
    imbalance = np.zeros(shape, dtype=np.int32)
    containing = [[s for s in sets if i in s] for i in range(n)]
    for group in sets:
        if family == "route" and root not in group:
            continue
        term = 1
        for i in group:
            colour = code[i]
            sign = 1 - 2 * (colour % 2)
            link = containing[i].index(group)
            if i == root:
                sign *= colour // 2 == link
            elif family == "partial":
                sign *= colour // 2 == int(special[i] == link)
            elif family == "equal":
                sign *= colour // 2 == 0
            term = term * sign.reshape((1,) * i + (r,) + (1,) * (n - i - 1))
        imbalance += term
    den = 1 if family == "route" else 1 + comb(n - 1, h)
    assert np.max(np.abs(imbalance)) <= den and imbalance.sum() == 0
    return imbalance, root, den


def full(n, h, family, seed=0):
    imbalance, root, den = words(n, h, family, seed)
    m = comb(n - 1, h - 1)
    r = 2 * m
    best = {}
    fixed = []
    if seed:
        pairs, true_root = layouts(np.random.default_rng(seed), 1, n, family)
        assert true_root[0] == root
    # One array per possible set of answered questions. Its axes record the
    # actual replies. First compute the terminal gains of optimal guesses.
    for s in combinations(range(n), h):
        raw = imbalance.sum(axis=tuple(i for i in range(n) if i not in s))
        for axis in range(h):
            assert not raw.sum(axis=axis).any()  # every proper subset is worthless
        if seed:
            cell = raw / (den * r ** (n - h))
            np.testing.assert_array_equal(cell, pairs[0, s[0], :, s[1], :])
        best[s] = abs(raw)
        fixed.append(int(best[s].sum()))
    # Work backwards, maximising separately at each observed answer tuple.
    for length in reversed(range(h)):
        for s in combinations(range(n), length):
            options = []
            for i in range(n):
                if i in s:
                    continue
                key = tuple(sorted(s + (i,)))
                options.append(best[key].sum(axis=key.index(i)))
            best[s] = np.maximum.reduce(options)
    unit = 2 * den * r**n
    adaptive = F(int(best[()]), unit)
    precommit = F(max(fixed), unit)
    assert adaptive == m * precommit
    assert adaptive == F(1, 2) if family == "route" else adaptive == F(1, 2 * den * m ** (h - 1))
    assert int(best[(root,)].sum()) == best[()]
    if family != "route":
        assert len(set(fixed)) == 1
    if h == 2:
        assert (
            abs(
                float(adaptive)
                + 0.5
                - optimum(n, "equal" if family == "partial" else family)["adaptive"]
            )
            < 1e-14
        )
        assert all(
            best[(i,)].sum() < best[()]
            for i in range(n)
            if i != root and (n > 3 or family != "partial")
        )
    return dict(
        n=n,
        h=h,
        law=family,
        words=r**n,
        ratio=m,
        fixed_gain=str(precommit),
        adaptive_gain=str(adaptive),
        sets=len(fixed),
    )


def check():
    rows = []
    for n in range(3, 7):
        for f in ("route", "equal", "partial"):
            rows.append(full(n, 2, f, 117 + n))
    for n, h in ((4, 3), (5, 3), (5, 4), (5, 5)):
        for f in ("route", "equal"):
            rows.append(full(n, h, f))
    return rows


if __name__ == "__main__":
    import json

    print(json.dumps(check(), indent=1))
