"""Test a preselected separating direction on extra simulated headings."""

import argparse
import csv

import numpy as np

from predict import DATA, diameters, inputs, rays, store_rows


def guards(n, a, phase, budget):
    b = int(np.ceil(a - n // 4))
    initial = diameters(b, round(a), n, 1)
    near = (phase + np.array([-1, 0, n // 2 - 1, n // 2])) % n
    extra = np.arange(budget) * (n // budget)
    return np.unique(np.concatenate((initial, near, extra)))


def guard_gap(z, ids, axis, phase, n):
    vals = (z - z[0]) @ axis
    above = (ids - phase) % n < n // 2
    return max(0.0, (np.min(vals[above]) - np.max(vals[~above])) / 2)


def guard_rows(tag, jobs):
    with (DATA / f"{tag}-halves.csv").open() as f:
        rows = list(csv.DictReader(f))
    grid, rr, n, offset = inputs(tag)
    # The ten-point rule can select one of three adjacent phases. Schedule
    # every needed boundary once per centre and deadline for all the radii.
    items = []
    for i, j in np.ndindex(len(grid), 4):
        a = float(rows[i * 12 + j]["fast"])
        b = int(np.ceil(a - n // 4))
        union = np.unique(np.concatenate([guards(n, a, b + step, 32) for step in [-1, 0, 1]]))
        items.append(union)
    width = max(map(len, items))
    ids = np.stack([np.pad(item, (0, width - len(item)), mode="edge") for item in items]).reshape(
        len(grid), 4, width
    )
    z = rays(grid, (ids + offset) * 2 * np.pi / n, rr, jobs=jobs)
    output = []
    for row, (i, k, j) in zip(rows, np.ndindex(len(grid), len(rr), 4), strict=True):
        a = float(row["fast"])
        phase = int(row["ten_phase"])
        axis = np.array([float(row["w0"]), float(row["w1"])])
        result = {name: row[name] for name in ["centre", "radius", "periods"]}
        for budget in (16, 32):
            needed = guards(n, a, phase, budget)
            loc = np.searchsorted(ids[i, j], needed)
            assert np.all(ids[i, j, loc] == needed)
            result[f"gap{budget}"] = guard_gap(z[i, j, k, loc], needed, axis, phase, n)
            result[f"count{budget}"] = len(needed)
        output.append(result)
    return output


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--jobs", type=int, default=12)
    cli.add_argument("--panels", nargs="+", default=["fresh", "wide", "check", "challenge"])
    args = cli.parse_args()
    for tag in args.panels:
        store_rows(DATA / f"{tag}-guard.csv", guard_rows(tag, args.jobs), args.write)
