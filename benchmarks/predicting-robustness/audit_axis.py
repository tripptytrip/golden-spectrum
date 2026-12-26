"""Optional all-direction check of one preselected axis. No measured-order reader."""

import argparse
import csv

import numpy as np

from physical import check_direction, margin
from predict import DATA, inputs, physics, store_rows


def check(tag, jobs):
    with (DATA / f"{tag}-halves.csv").open() as f:
        forecasts = list(csv.DictReader(f))
    g, r, n, offset = inputs(tag)
    clouds = physics.simulate.sitnikov(2048, n, jobs, g, r, shift=offset)[3]
    rows = []
    for q, z in zip(forecasts, clouds.reshape(-1, n, 2), strict=True):
        axis = np.array([float(q["w0"]), float(q["w1"])])
        cut = (int(q["ten_phase"]) + np.arange(n // 2)) % n
        lower = check_direction(z, cut, (cut + n // 2) % n, axis)
        upper = float(q["ten"])
        full = margin(z, cut, (cut + n // 2) % n)[0]
        assert lower <= full + 5e-11 and full <= upper + 5e-11, (q, lower, full)
        rows.append(
            {**{k: q[k] for k in ("centre", "radius", "periods")}, "lower": lower, "direct": full}
        )
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--jobs", type=int, default=12)
    cli.add_argument(
        "--panels", nargs="+", default=["development", "fresh", "wide", "check", "challenge"]
    )
    args = cli.parse_args()
    if not __debug__ or args.jobs <= 0:
        cli.error("Enable assertions and use positive job count.")
    for tag in args.panels:
        rows = check(tag, args.jobs)
        store_rows(DATA / f"{tag}-lower.csv", rows, args.write)
        print(tag, "positive lower checks", sum(r["lower"] > 0 for r in rows), flush=True)
