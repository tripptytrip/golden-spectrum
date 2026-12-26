"""Certify signs of the response on the entire signal interval with rational arithmetic."""

import json
from fractions import Fraction as F
from math import comb

from train import ROOT, SEEDS


def gap(rho, w):
    # Difference between the two-sign average and the all-zero embedding.
    x, b, *out = w
    d = [max(F(0), rho * abs(u) - abs(v)) / 2 for u, v in zip(x, b, strict=True)]
    return [sum(p * q for p, q in zip(row, d, strict=True)) for row in out]


def check(folder=ROOT / "data"):
    rows = []
    for seed in SEEDS:
        # Exact binary rationals of the stored IEEE double parameters.
        w = [
            [F(z) for z in row]
            for row in json.loads((folder / f"fit-{seed}.json").read_text())["weights"]
        ]
        knots = {F(0), F(1)} | {
            abs(b / x) for x, b in zip(*w[:2], strict=True) if x and abs(b) < abs(x)
        }
        knots = sorted(knots)
        floor = min(abs(b / x) for x, b in zip(*w[:2], strict=True) if x)
        assert 0 < floor < 1 and floor == knots[1]
        # Between knots every component is affine.
        for rho in knots:
            vals = gap(rho, w)
            assert all(v == 0 for v in vals) if rho <= floor else min(vals) > 0
        n = 3
        while F(1, 1 + comb(n - 1, 2)) > floor:
            n += 1
        z = [w[0], [F(0)] * 8, *w[2:]]
        assert min(gap(F(1), z)) > 0
        rows.append(
            dict(
                seed=seed,
                cutoff=str(floor),
                approx=float(floor),
                last_equal_n=n - 1,
                knots=len(knots),
                slopes=[float(v) for v in gap(F(1), z)],
            )
        )
    return rows


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
