"""Pick two or three labelled starts for a one-sided test of the proposed half."""

import argparse
import csv
from itertools import combinations, product

import numpy as np

from predict import DATA, inputs, margin, physics, store_rows


def radius(z, i, j, k):
    # Point i against the opposing segment [j,k]. Use k=-1 for a pair.
    delta = z[i] - z[j]
    if k >= 0:
        e = z[k] - z[j]
        if e @ e > 0:
            delta = delta - e * np.clip((delta @ e) / (e @ e), 0.0, 1.0)
    return np.linalg.norm(delta) / 2


def witness(z, yes, no, value, axis):
    if value <= 0:
        return (-1, -1, -1)
    # The support faces are extrema along the optimal axis. Select labels
    # in a small numerical band and verify the resulting distance directly.
    proj = (z - z[0]) @ axis
    fuzz = 1.0e-12 * max(1.0, np.ptp(proj))
    left = yes[proj[yes] <= proj[yes].min() + fuzz]
    right = no[proj[no] >= proj[no].max() - fuzz]
    pairs = [(i, j, -1) for i, j in product(left, right)]
    triples = [
        (i, j, k)
        for a, b in [(left, right), (right, left)]
        for i in a
        for j, k in combinations(b, 2)
    ]
    for ids in pairs + triples:
        if abs(radius(z, *ids) - value) <= 5.0e-13 + 1.0e-9 * value:
            return ids
    raise ArithmeticError("Support labels unresolved at working precision")


def select(panel, jobs):
    grid, rr, n, offset = inputs(panel)
    with (DATA / f"{panel}-halves.csv").open() as f:
        forecasts = list(csv.DictReader(f))
    virtual = physics.simulate.sitnikov(2048, n, jobs, grid, rr, shift=offset)[3]
    rows = []
    for q, z in zip(forecasts, virtual.reshape(-1, n, 2), strict=True):
        yes = (int(q["ten_phase"]) + np.arange(n // 2)) % n
        no = (yes + n // 2) % n
        full, axis = margin(z, yes, no)
        i, j, k = witness(z, yes, no, full, axis)
        rows.append(
            {
                **{key: q[key] for key in ("centre", "radius", "periods", "ten_phase")},
                "point": i,
                "opposite": j,
                "other": k,
            }
        )
    return rows


def score(panel, jobs, rows):
    grid, rr, n, offset = inputs(panel)
    with (DATA / f"{panel}-reference.csv").open() as f:
        reference = list(csv.DictReader(f))
    render = physics.simulate.sitnikov(4096, n, jobs, grid, rr, shift=offset)[3]
    count = np.zeros((2, 2), dtype=int)
    errors = []
    for q, b, z in zip(rows, reference, render.reshape(-1, n, 2), strict=True):
        assert all(float(q[x]) == float(b[x]) for x in ("centre", "radius", "periods"))
        real = float(b["chosen"])
        i, j, k = (int(q[x]) for x in ("point", "opposite", "other"))
        if i < 0:
            assert real == 0
            continue
        assert real > 0
        side = (np.arange(n) - int(q["ten_phase"])) % n < n // 2
        assert side[i] != side[j] and (k < 0 or side[i] != side[k])
        limit = radius(z, i, j, k)
        assert limit >= real - 1.0e-12
        errors.append(abs(limit / real - 1))
        count[int(b["eligible"]), int(k >= 0)] += 1
    print(
        panel,
        "pairs/triples, outside and inside eligible set",
        count.tolist(),
        "within 1%",
        np.sum(np.array(errors) <= 0.01),
        "of",
        len(errors),
        "maximum relative error",
        max(errors),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--jobs", type=int, default=12)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if not __debug__ or args.jobs <= 0:
        cli.error("Use assertions and a positive job count.")
    for panel in ("check", "challenge"):
        rows = select(panel, args.jobs)
        store_rows(DATA / f"{panel}-witness.csv", rows, args.write)
        score(panel, args.jobs, rows)
