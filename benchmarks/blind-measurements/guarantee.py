"""Exact margins for an arbitrary pair on nine predetermined panels, with no rate inputs."""

import csv
import json
from fractions import Fraction
from math import comb

from report import DATA


def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def projected(a, m, b):
    D = 100 - a
    K = 51 - a
    count = comb(D, K)
    return tuple(
        Fraction(choose(m - b, i - b) * choose(D - m + b, K - i + b), count) for i in [0, 1]
    )


def check_projection(a):
    # m reversals on a specimen, of which b fall in the a selected anchors.
    # Check the coordinatewise envelope for both blanks and singles.
    D = 100 - a
    blanks, singles = projected(a, 2, 0)
    X = singles / 2
    Z = (1 + blanks) / 2
    W = Fraction(99, 100)
    rows = []
    for m in range(2, 101, 2):
        values = [projected(a, m, b) for b in range(max(0, m - D), min(a, m) + 1)]
        z = max(v[0] for v in values)
        x = max(v[1] for v in values)
        if m <= D:
            assert projected(a, m, 0) == (z, x)
        # A component with m flips diluted with blanks to have expectation one.
        xx = x / m
        zz = (z + m - 1) / m
        assert 0 <= xx <= X and zz <= W - (W - Z) * xx / X
        rows.append([a, m, str(x), str(z), str(xx / X), str(W - (W - Z) * xx / X - zz)])
    return X, Z, W, rows


def polynomial(n, x, z):
    return [comb(n, i) * x**i * z ** (n - i) for i in range(n + 1)]


def combine(a, b, lower=True):
    return sum(u * v for i, u in enumerate(a) for j, v in enumerate(b) if (i + j < 9) == lower)


def rate(h, epsilon=Fraction()):
    # Under odd parity, a forced pair with mass 2*epsilon gives probability 1/2+epsilon.
    first = polynomial(h, Fraction(1, 2) + epsilon, Fraction(1, 2) - epsilon)
    second = polynomial(29 - h, Fraction(51, 100), Fraction(49, 100))
    return combine(first, second)


def main():
    X, Z, W, left = check_projection(0)
    x, z, w, right = check_projection(2)
    assert W == w and X == Fraction(833, 3300) and Z == Fraction(2042, 3300)
    assert x == Fraction(49, 194) and z == Fraction(121, 194)
    with (DATA / "projection.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            ["anchors", "reversals", "single_upper", "blank_upper", "pair_mix", "slack"]
        )
        writer.writerows(left + right)
    coeff = []
    with (DATA / "bounds.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            ["uniform_pair_components", "targeted_pair_components", "numerator", "denominator"]
        )
        for i in range(21):
            for j in range(10):
                prob = combine(polynomial(i, X, Z), polynomial(j, x, z), False) * W ** (29 - i - j)
                coeff.append((prob, i, j))
                assert prob < Fraction(1, 100)
                writer.writerow([i, j, prob.numerator, prob.denominator])
    worst, i, j = max(coeff)
    assert rate(9) < Fraction(1, 100) < rate(10, Fraction(1, 100000))
    out = dict(
        odd=str(rate(9)),
        even=str(worst),
        coefficient=[i, j],
        odd_ten=str(rate(10, Fraction(1, 100000))),
    )
    print(float(rate(9)), float(worst), i, j, float(rate(10, Fraction(1, 100000))))
    (DATA / "bounds.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
