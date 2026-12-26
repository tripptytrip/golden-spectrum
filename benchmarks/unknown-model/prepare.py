"""Save the force library and pre-observation settings. No flight integrations."""

import csv
from math import hypot

import numpy as np

from physics import DATA, F, H, J, K, M, U, Z, contact, design, offsets

SEED = 26001251


def prepare():
    DATA.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEED)
    with (DATA / "laws.csv").open("w", newline="") as out:
        tab = csv.writer(out, lineterminator="\n")
        tab.writerow(["law", "central_acceleration"] + [f"slope_{j}" for j in range(40)])
        for j in range(64):
            level = -rng.uniform(1.005, 1.995)
            slopes = rng.uniform(-K, K, 40)
            tab.writerow([f"new_{j:02}", level, *slopes])
    with (DATA / "protocols.csv").open("w", newline="") as out:
        tab = csv.writer(out, lineterminator="\n")
        tab.writerow(
            [
                "centre_fraction",
                "error_fraction",
                "time",
                "clock",
                "tilt",
                "threshold",
                "nominal_tilt",
                "nominal_threshold",
                "rate_bound",
                "position_bound",
                "rate_contact",
                "rate_b",
                "position_contact",
                "position_b",
                "fast_rate",
            ]
        )
        t = 0.0094
        delta = 1e-8
        k = 0.25
        for d in (0.25, 0.05):
            ell = t / 2
            n = hypot(1, ell)
            # Baseline designed as if the acceleration were known to be constant.
            alt = design(t, d, k, "constant", 0)[1]
            threshold = (Z - F * t * (t / 2 - alt)) / hypot(1, alt)
            clockcost = (U + M * (t + delta + ell)) * delta / n
            row = [d, k, t, delta, ell, Z / n, alt, threshold]
            for kind in ("rate", "position"):
                row.append((design(t, d, k, kind)[0] - clockcost) / H)
            for kind in ("rate", "witness"):
                tau = contact(d, k, kind)[0]
                row.extend((tau, offsets(tau, d, k, kind)[1]))
            row.append(5 * J)
            tab.writerow(row)


if __name__ == "__main__":
    prepare()
