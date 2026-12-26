"""Suggest a boundary and two identifiable trials without rendering a full ring."""

import argparse

import numpy as np

from compare import decide, predict_boundary
from physics import cubic, limits, order_score, reduce, simulate


def probe(centre, radius, periods, n, offset=0.0, query=False):
    if (
        periods not in simulate.STOPS
        or n < 8
        or n & (n - 1)
        or radius <= 0
        or not 0 <= centre[0] < 1
    ):
        raise ValueError(
            "Use 1, 2, 4 or 8 periods, a power of two >=8, positive radius and elliptic eccentricity."
        )
    grid = np.array([centre], dtype=float)
    index = simulate.STOPS.index(periods)
    raw = cubic(grid, jobs=1)[0, index]
    a, scale, err, _, stretch = reduce(raw)
    low, high = limits(a, n, offset)
    rho = order_score(raw[6:], radius, n, offset)
    outcome = "original" if rho < 1 else "disrupted"
    print(
        f"Linear stretch {stretch:.6g}. Quadratic order score {rho:.6g}. Model prediction {outcome}."
    )
    print(
        f"Bend {radius * scale:.6g}. Shear thresholds {low:.6g} and {high:.6g}. Relative tensor residual {err:.4g}."
    )
    i, k, axis = predict_boundary(raw, n, offset)
    m = n // 2
    print(
        f"Candidate half starts at {i % m} modulo {m}. Check opposite trials {k % n} and {(k + m) % n}."
    )
    print(
        "If the proposed grouping places both trials on the same side, reject it. Separation alone is inconclusive."
    )
    if query:
        # Two samples exactly half a turn apart, evaluated in a separate integration.
        pair = simulate.sitnikov(
            4096,
            2,
            1,
            grid,
            np.array([radius], float),
            shift=2 * ((k % n) + offset) / n,
            until=periods,
        )[3][0, 0, index]
        contrast = axis @ (pair[0] - pair[1])
        print(
            f"Two-trajectory proposal starts at {decide(i, k, n, contrast)} modulo {m}. This is a prediction only."
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--centre", type=float, nargs=4, metavar=("ECC", "PHASE", "HEIGHT", "SPEED"), required=True
    )
    p.add_argument("--radius", type=float, required=True)
    p.add_argument("--periods", type=int, required=True)
    p.add_argument("--n", type=int, default=512)
    p.add_argument("--offset", type=float, default=0.0)
    p.add_argument("--query", action="store_true")
    args = p.parse_args()
    probe(args.centre, args.radius, args.periods, args.n, args.offset, args.query)
