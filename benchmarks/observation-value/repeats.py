"""Exact finite checks of the bound on the first useful independent sample size."""

from fractions import Fraction as F
from itertools import combinations, product
from math import comb, factorial


def compressed(m, trials):
    # Hidden state j is the number of ones among m fair hidden bits. One
    # anonymous observation is a Bernoulli draw of parameter j/m.
    # Group ordered transcripts by the number of ones.
    correct = 0
    for ones in range(trials + 1):
        mass = [0, 0]
        for j in range(m + 1):
            weight = comb(m, j) * j**ones * (m - j) ** (trials - ones)
            mass[j % 2] += weight
        correct += comb(trials, ones) * max(mass)
    return F(correct, (1 << m) * m**trials) - F(1, 2)


def with_names(m, trials):
    # The labelled experiment succeeds precisely when all bits are seen,
    # apart from guessing on the remaining trials. Count histories by the
    # number of distinct positions seen so far.
    paths = [1] + [0] * m
    for _ in range(trials):
        paths = [k * paths[k] + (m + 1 - k) * paths[k - 1] if k else 0 for k in range(m + 1)]
    return F(paths[-1], 2 * m**trials)


def check():
    cases = []
    for m in range(1, 13):
        for steps in range(m + 2):
            a = compressed(m, steps)
            b = with_names(m, steps)
            assert 0 <= a <= b <= F(1, 2)
            if steps < m:
                assert a == b == 0
            elif steps == m:
                assert a == b == F(factorial(m), 2 * m**m)
            else:
                assert a / b == F(2 * comb(m, m // 2), 1 << m)
                assert (a < b) == (m >= 3)
        cases.append(
            dict(
                laws=m + 1,
                first_useful=m,
                gain=str(compressed(m, m)),
                one_later_anonymous=str(a),
                one_later_labelled=str(b),
            )
        )
    # For three equally likely states and a pair of tied actions, enumerate
    # all triples of distinct 3-category laws with integer counts out of 4.
    # A nonzero centred contrast of height <= 3 must be visible by two draws.
    laws = [v for v in product(range(5), repeat=3) if sum(v) == 4]
    ds = [v for v in product(range(-3, 4), repeat=3) if sum(v) == 0 and v > (0, 0, 0)]
    by_length = [0, 0, 0]
    for rows in combinations(laws, 3):
        for d in ds:
            for t in (1, 2):
                useful = False
                for obs in product(range(3), repeat=t):
                    contrast = 0
                    for w, p in zip(d, rows, strict=True):
                        for y in obs:
                            w *= p[y]
                        contrast += w
                    useful |= contrast != 0
                if useful:
                    by_length[t] += 1
                    break
            else:
                raise AssertionError((d, rows))
    assert sum(by_length) == comb(len(laws), 3) * len(ds)
    # A fixed biased prior and a weak binary sensor can delay any gain
    # beyond T observations. Successive likelihood ratios are bounded.
    for T in range(1, 101):
        assert F(4 * T + 1, 4 * T - 1) ** T < 2
    return dict(sharp=cases, three_laws=dict(first=by_length[1], second=by_length[2]))


if __name__ == "__main__":
    print(check())
