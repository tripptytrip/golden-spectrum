"""Forecast the noise tolerance for an unseen Sitnikov ring from known inputs."""

import argparse

import numpy as np

from physical import check_direction, margin
from predict import (
    STOPS,
    diameters,
    inputs,
    odd,
    options,
    per_ring,
    physics,
    rays,
    samples,
    variation,
)
from screen import guard_gap, guards
from witness import witness


def predict(grid, r, n, offset, periods, only_centre=False, audit=False, layers=False):
    slot = STOPS.index(periods)
    raw = physics.cubic(grid, steps=2048, jobs=1)[0, slot]
    u, s, v = np.linalg.svd(raw[2:6].reshape(2, 2))
    a = np.arctan2(v[0, 1], v[0, 0]) * n / (2 * np.pi) - offset
    m = n // 2
    b = int(np.ceil(a - n // 4))
    angle = (np.array([b, b - 1]) + offset) * (2 * np.pi / n)
    coeff = variation(grid, np.tile(angle, (1, 4, 1)), jobs=1)[0, slot]
    first, phase = odd(coeff, 5, r, u[:, 0], b)
    print(f"Proposed grid offset for the tangent half   {(a + offset + 0.5) % 1:.8f} spacings")
    print(f"Linear stretch   {s[0]:.8g}")
    print(f"Centre only, fifth order   start {phase % m}   estimated radius {first:.10g}")
    if only_centre:
        return
    rr = np.array([r], float)

    def render(ids):
        return rays(grid, np.tile((ids + offset) * (2 * np.pi / n), (1, 4, 1)), rr, jobs=1)[
            0, slot, 0
        ]

    ids = diameters(b, round(a), n, 1)
    z = render(ids)
    (upper, start, w), count = options(z, b)
    if start % n >= m:
        w = -w
    start %= m
    print(
        f"Ten simulated starts   start {start}   upper limit {upper:.10g}   positive patterns {count}"
    )
    chosen = guards(n, a, start, 16)
    more = np.setdiff1d(chosen, ids)
    values = np.empty((len(chosen), 2))
    values[np.searchsorted(chosen, ids)] = z
    if len(more):
        values[np.searchsorted(chosen, more)] = render(more)
    probe = guard_gap(values, chosen, w, start, n)
    kept = upper > 0 and probe >= upper / 1.01
    print(
        f"Screen using {len(chosen)} distinct starts   "
        + ("tentative forecast" if kept else "withhold")
    )
    if layers:
        use = samples(n, a)
        row, moves = per_ring(n, offset, a, raw, coeff, r, use, render(use))
        print(f"Conditional layer predictions from {len(use)} selected starts")
        for q in moves:
            if q["estimate"] > 0:
                print(
                    f"    {2 * q['h']} to {q['h']}   phase {q['phase']}   radius {q['estimate']:.10g}"
                )
        if row["last_width"]:
            print(
                f"    1 to {row['last_width']}   phase {row['last_phase']}   radius {row['last']:.10g}"
            )
    if audit:
        points = render(np.arange(n))
        yes = (np.arange(m) + start) % n
        no = (yes + m) % n
        lower = check_direction(points, yes, no, w)
        actual, axis = margin(points, yes, no)
        print(
            f"All {n} simulated starts   fixed-axis lower limit {lower:.10g}   full margin {actual:.10g}"
        )
        print(f"Numerical bracket   [{lower:.10g}, {upper:.10g}]")
        if actual > 0:
            try:
                i, j, k = witness(points, yes, no, actual, axis)
                other = f"segment between {j} and {k}" if k >= 0 else f"point {j}"
                print(
                    f"One-sided test   point {i} against {other}. Half their distance gives an upper limit."
                )
            except ArithmeticError as exc:
                print(str(exc))
        print(
            "This checks the specified half in the simulated flow. Instrument and model errors require separate bounds."
        )
        return actual
    print(
        "Sparse predictions can overestimate the margin. Use --audit for the whole numerical ring."
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    state = cli.add_mutually_exclusive_group(required=True)
    state.add_argument("--centre", nargs=4, type=float, metavar=("ECC", "PHASE", "Z", "V"))
    state.add_argument("--example", choices=["stable", "miss"])
    cli.add_argument("--radius", type=float)
    cli.add_argument("--periods", type=int, choices=STOPS)
    cli.add_argument("--n", type=int)
    cli.add_argument("--offset", type=float)
    cli.add_argument("--only-centre", action="store_true")
    cli.add_argument("--layers", action="store_true")
    cli.add_argument("--audit", action="store_true")
    cli.add_argument("--noise", type=float, help="postulated nonnegative per-point noise radius")
    cli.add_argument(
        "--model-error",
        type=float,
        help="assumed upper bound on per-point model and integration error",
    )
    p = cli.parse_args()
    if p.example:
        if any(x is not None for x in [p.n, p.radius, p.offset, p.periods]):
            cli.error("Examples fix their radius, time, grid size and offset.")
        tag, i, p.radius, p.periods = (
            ("check", 0, 0.02, 4) if p.example == "stable" else ("challenge", 75, 0.1, 8)
        )
        g, _, p.n, p.offset = inputs(tag)
        grid = g[i : i + 1].copy()
    else:
        p.n = 512 if p.n is None else p.n
        p.offset = 0.0 if p.offset is None else p.offset
        grid = np.array([p.centre], float)
    if (
        p.radius is None
        or p.periods is None
        or p.radius <= 0
        or not (0 <= grid[0, 0] < 1)
        or p.n < 32
        or p.n & (p.n - 1)
        or not np.isfinite([*grid[0], p.radius, p.offset]).all()
    ):
        cli.error(
            "Use a positive radius, a deadline, elliptic eccentricity, finite inputs and a power of two N >= 32."
        )
    if p.only_centre and (p.layers or p.audit):
        cli.error("The layer and audit options require additional trajectories.")
    if (p.noise is not None or p.model_error is not None) and (
        not p.audit
        or None in (p.noise, p.model_error)
        or min(p.noise, p.model_error) < 0
        or not np.isfinite([p.noise, p.model_error]).all()
    ):
        cli.error(
            "A conditional decision needs --audit, --noise and --model-error, with nonnegative finite radii."
        )
    print(f"Grid   {p.n} states   offset {p.offset}   radius {p.radius}   periods {p.periods}")
    print(
        "Starts are zero-based. A named half includes the next N/2 labels including its start. Complements agree."
    )
    radius = predict(grid, p.radius, p.n, p.offset, p.periods, p.only_centre, p.audit, p.layers)
    if p.noise is not None:
        if radius > p.noise + p.model_error:
            decision = "separation persists under the assumed bounds"
        elif radius + p.model_error <= p.noise:
            decision = "the specified noise budget can erase separation"
        else:
            decision = "inconclusive"
        print("Conditional decision   " + decision)


if __name__ == "__main__":
    main()
