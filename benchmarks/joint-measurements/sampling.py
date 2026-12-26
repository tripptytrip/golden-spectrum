"""Exact finite-sample minimax errors, with small direct enumeration checks."""

import csv
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def laws(d, k, mode):
    # Common denominator, odd single, odd empty, even single, even empty.
    assert d % 2 == 0 and 1 <= k <= d
    if k == 1:
        return d, 1, d - 1, 1, d - 1
    if mode == "original":
        return d, k, d - k, 0, d - 1
    if mode == "rotating":
        assert k == 2
        return d * (d - 1), 2 * (d - 1), (d - 2) * (d - 1), 2 * (d - 2), (d - 2) * (d - 1) + 1
    assert mode == "fixed"
    if k * 2 <= d:
        return d, k, d - k, k, d - k
    m = k - k % 2
    return d * m, k * m, (d - k) * m, (d - k) * m, k * m - (2 * k - d)


def error(law, n):
    """Integer overlap of two product measures. A double hit always implies even."""
    den, a, b, x, z = law
    assert a + b == den and a >= x and z >= b and x + z <= den
    if not n:
        return 1, 2, 0
    if b == 0:
        assert x == 0
        return 0, 1, 1
    # Start with all compatible even outcomes. Where odd has less probability,
    # replace the corresponding summand. The likelihood ratio is monotone.
    num = (x + z) ** n
    odd = b**n
    even = z**n
    threshold = 0
    while odd < even:
        num += odd - even
        j = threshold
        threshold += 1
        if j == n:
            break
        odd = odd * (n - j) * a // ((j + 1) * b)
        even = even * (n - j) * x // ((j + 1) * z)
    return num, 2 * den**n, threshold


def cutoff(law):
    den, a, b, x, z = law
    if (a, b) == (x, z):
        return None

    def enough(n):
        num, div, _ = error(law, n)
        return num * 100 <= div

    lo, hi = 0, 1
    while not enough(hi):
        lo, hi = hi, 2 * hi
    while hi > lo + 1:
        mid = (hi + lo) // 2
        if enough(mid):
            hi = mid
        else:
            lo = mid
    u, v, _ = error(law, lo)
    w, m, j = error(law, hi)
    assert u * 100 > v and w * 100 <= m
    return hi, u / v, w / m, j


def covers(d):
    # Two copies of each edge, grouped into arbitrary nonempty even sets.
    # Empty trials fill the remaining rows up to 2d.
    blocks = [mask for mask in range(1, 1 << d) if mask.bit_count() % 2 == 0]

    def visit(index, left, prefix):
        if not any(left):
            yield prefix + (0,) * (2 * d - len(prefix))
            return
        for i in range(index, len(blocks)):
            mask = blocks[i]
            new = tuple(x - ((mask >> j) & 1) for j, x in enumerate(left))
            if min(new) >= 0:
                yield from visit(i, new, (*prefix, mask))

    yield from visit(0, (2,) * d, ())


def check():
    checked = 0
    for d in (4, 6):
        for rows in covers(d):
            for k in range(1, d + 1):
                mask = (1 << k) - 1
                count = [(row & mask).bit_count() for row in rows]
                den, _, _, x, z = laws(d, k, "fixed")
                assert count.count(1) * den <= 2 * d * x
                assert sum(j >= 2 for j in count) * den >= 2 * d * (den - x - z)
            den, _, _, x, z = laws(d, 2, "rotating")
            doubles = sum(comb(row.bit_count(), 2) for row in rows)
            assert doubles * den >= 2 * d * comb(d, 2) * (den - x - z)
            checked += 1
    # Direct overlap across all sequences of observable count categories.
    for d in (4, 6, 8):
        for k in range(1, d + 1):
            for mode in ("fixed", "original", "rotating"):
                if mode == "rotating" and k != 2:
                    continue
                law = laws(d, k, mode)
                den, a, b, x, z = law
                for n in range(6):
                    overlap = 0
                    for word in product(range(3), repeat=n):
                        odd = even = 1
                        for e in word:
                            odd *= (b, a, 0)[e]
                            even *= (z, x, den - z - x)[e]
                        overlap += min(odd, even)
                    num, div, _ = error(law, n)
                    assert Fraction(num, div) == Fraction(overlap, 2 * den**n)
    return checked


def main():
    print("Even populations enumerated", check(), flush=True)
    with (DATA / "sampling.csv").open("w") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            [
                "mode",
                "d",
                "k",
                "den",
                "odd_one",
                "odd_none",
                "even_one",
                "even_none",
                "n",
                "error_before",
                "error_at",
                "singles_for_odd",
            ]
        )
        for mode, k in [
            ("original", 2),
            ("rotating", 2),
            *[("fixed", k) for k in (2, 50, 51, 52, 55, 60, 75, 90, 99, 100)],
        ]:
            law = laws(100, k, mode)
            result = cutoff(law)
            out.writerow([mode, 100, k, *law, *(result or ("", 0.5, 0.5, ""))])
            print(mode, k, result, flush=True)


if __name__ == "__main__":
    main()
