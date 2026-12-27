"""Held-out challenges for every numeric policy and a second integrator for hard cases."""

import json

import numpy as np

from audit import save
from orbit import DATA, MODEL, calibrate, score, world
from propose import DT

# isort: split
from crosscheck import measured
from evaluate import challenge


def run():
    policies = json.loads((DATA / "policies.json").read_text())
    out = []
    for panel, n, seed, full, edge in [
        ("uniform", 4096, 27001235, False, False),
        ("limit", 4096, 27001236, False, True),
        ("all_labels", 128, 27001237, True, True),
    ]:
        x, e, p = world.cases(n, seed, edge=edge)
        lo, hi = calibrate.ranges(x, MODEL)
        exact = score(x, MODEL)
        for m in policies:
            if m["learned"] == "refuse":
                continue
            t = float(m["time"])
            z, y, label, centre, clock = challenge(e, p, t, DT, full)
            bins = m["cuts"]
            q = np.array(m["thresholds"])
            assert np.all(np.diff(q) < 0)
            clean = y * (z - q[np.searchsorted(bins, exact)])
            # Extreme possible thresholds suffice because q is monotone.
            idx = np.where(
                y > 0, np.searchsorted(bins, lo), np.searchsorted(bins, hi, side="right")
            )
            worst = y * (z - q[idx])
            i, j = np.unravel_index(worst.argmin(), worst.shape)
            other = measured(e[j], p[j], label[i, 0], centre[i, 0], DT * clock[i, 0], t)
            err = abs(z[i, j] - other)
            assert err < 1e-8 and np.all(clean >= worst)
            out.append(
                {
                    "panel": panel,
                    "time": m["time"],
                    "messages": len(q),
                    "tests": z.size,
                    "clean_errors": (clean <= 0).sum(),
                    "any_errors": (worst <= 0).sum(),
                    "orbits_wrong": (worst <= 0).any(0).sum(),
                    "margin": worst[i, j],
                    "check_difference": err,
                    "case": j,
                    "phase": p[j],
                    "label": label[i, 0],
                    "centre": centre[i, 0],
                    "clock": clock[i, 0],
                    "threshold": q[idx[i, j]],
                }
            )
            if worst.min() <= 0:
                print(out[-1], flush=True)
    save("fresh", out)
    print(
        "Cases, errors, max discrepancy",
        sum(r["tests"] for r in out),
        sum(r["any_errors"] for r in out),
        max(r["check_difference"] for r in out),
    )


if __name__ == "__main__":
    run()
