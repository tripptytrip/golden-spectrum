"""Integer certificates for rotating panels. No discretisation of the even population."""

import csv
import json
from fractions import Fraction
from math import comb
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
CASES = ((50, 29, 8), (51, 28, 8), (60, 18, 6))
D = 100


def panel(k):
    # Denominator D(D-1). Odd singles, odd blanks, pair-law singles,
    # pair-law blanks and all-or-none blanks.
    scale = D * (D - 1)
    a = k * (D - 1)
    x = k * (D - k)
    z = scale - x - comb(k, 2)
    w = (D - 1) ** 2
    return scale, a, scale - a, x, z, w


def chord(k, m):
    # An even population with m randomly placed reversals on 1/m of specimens.
    # Hypergeometric probabilities come from counting panels, conditional on a specimen.
    scale, _, _, x, z, w = panel(k)
    xs = Fraction(m * comb(D - m, k - 1), m * comb(D, k))
    zs = 1 - Fraction(comb(D, k) - comb(D - m, k), m * comb(D, k))
    slack = Fraction(w, scale) - zs - Fraction(w - z, x) * xs
    assert slack >= 0 and xs <= Fraction(x, scale)
    return xs, zs, slack


def certificate(k, n, t, out):
    scale, a, b, x, z, w = panel(k)
    # Upper bound. Condition on the set of specimens choosing the pair component
    # of the dominating mixture. Only the number of these specimens matters.
    odd = sum(comb(n, j) * a**j * b ** (n - j) for j in range(t))
    den = 2 * scale**n
    nums = []
    for r in range(n + 1):
        even = w ** (n - r) * sum(comb(r, j) * x**j * z ** (r - j) for j in range(t, r + 1))
        assert (even + odd) * 100 < den
        out.writerow([k, n, t, r, odd, even, den])
        nums.append(odd + even)
    # Lower bound. A 9:1 mixture of the two exchangeable even populations,
    # versus the odd population at n-1. Any adaptive full-width choice has
    # the same conditional count law and uniform singleton identities.
    h = n - 1
    num = sum(
        comb(h, j) * min((10 * a) ** j * (10 * b) ** (h - j), (9 * x) ** j * (9 * z + w) ** (h - j))
        for j in range(n)
    )
    denom = 2 * (10 * scale) ** h
    assert num * 100 > denom
    return dict(
        width=k,
        minimum=n,
        singles=t,
        worst_component_count=nums.index(max(nums)),
        upper=max(nums) / den,
        lower_previous=num / denom,
        previous_numerator=num,
        previous_denominator=denom,
        odd_conditional=2 * odd / den,
        even_conditional=2 * (max(nums) - odd) / den,
    )


def main():
    checked = 0
    for k in range(2, D):
        for m in range(2, D + 1, 2):
            chord(k, m)
            checked += 1
    results = []
    with (DATA / "mixtures.csv").open("w") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["k", "n", "singles", "r", "odd_num", "even_num", "twice_denominator"])
        for case in CASES:
            results.append(certificate(*case, out))
    print(checked, "chord checks")
    for r in results:
        print(r["width"], r["minimum"], r["upper"], r["lower_previous"])
    (DATA / "rotation.json").write_text(
        json.dumps(dict(chords=checked, results=results), indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
