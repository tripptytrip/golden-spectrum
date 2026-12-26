"""Separate follow-up testing a refusal band on time-dependent fields and the original laws."""

import csv
from math import hypot

import numpy as np

from physics import DATA, A, H, N
from score import fields, flights, scores, simulate

SEED = 26001252
GUARD = 0.012


def new_fields():
    grid = np.linspace(0, 0.014, 9)
    rng = np.random.default_rng(SEED)
    for i in range(64):
        level = rng.uniform(-1.99, -1.01)
        slopes = (-1) ** i * rng.uniform(0.045, 0.09, 8)
        levels = level + np.r_[0, np.cumsum(slopes * np.diff(grid))]
        yield f"fresh_{i:02}", "wider", grid, levels
    for rate in (0.09, 0.20):
        for sign in (-1, 1):
            levels = -1.5 + sign * rate * (grid - 0.0094 / 2)
            yield f"ramp_{sign * rate:+.2f}", "wider" if rate == 0.09 else "outside", grid, levels


def direct(p, end, grid, levels):
    _, labels, x, v = flights(p)
    ell = p["tilt"]
    q = end - ell
    projected = x + q * v
    for a, b, aa, ab in zip(grid, grid[1:], levels, levels[1:]):
        if a >= end:
            break
        width = min(end, b) - a
        slope = (ab - aa) / (b - a)
        projected += aa * ((q - a) * width - width**2 / 2) + slope * (
            (q - a) * width**2 / 2 - width**3 / 3
        )
    projected -= labels * A * (q * q + ell * ell) / 2
    return labels * projected / hypot(1, ell) / H - p["error_fraction"]


def evaluate(p, law, group, step, v, check):
    assert len(v) == 2 * N
    # v is signed and the sensor error points towards the opposite class.
    if group == "within":
        assert np.min(v) > GUARD
    if group == "wider":
        assert np.min(v) > -GUARD
    difference = np.max(abs(v - check))
    assert np.array_equal(np.sign(v), np.sign(check))
    assert np.array_equal(abs(v) <= GUARD, abs(check) <= GUARD)
    return {
        "law": law,
        "group": group,
        "clock_step": step,
        "count": len(v),
        "plain_wrong": int((v <= 0).sum()),
        "withheld": int((abs(v) <= GUARD).sum()),
        "guarded_wrong": int((v < -GUARD).sum()),
        "worst_h": f"{np.min(v):.10f}",
        "check_delta_h": f"{difference:.3g}",
    }


def run():
    with (DATA / "protocols.csv").open() as f:
        p = {
            k: float(v)
            for k, v in next(r for r in csv.DictReader(f) if r["centre_fraction"] == "0.05").items()
        }
    labels = flights(p)[1]
    for step in [-1, 0, 1]:
        end = p["time"] + 4e-9 * step
        for name, group, field, cuts in fields(p):
            if group == "outside":
                continue
            v = scores(p, *simulate(p, field, end, cuts, 256), labels)
            check = scores(p, *simulate(p, field, end, cuts, 128), labels)
            yield evaluate(p, name, "within", step, v, check)
        for name, group, grid, levels in new_fields():
            v = direct(p, end, grid, levels)

            def field(t, x, xs=grid, ys=levels):
                return np.interp(t, xs, ys)

            check = scores(p, *simulate(p, field, end, grid, 32), labels)
            yield evaluate(p, name, group, step, v, check)


if __name__ == "__main__":
    rows = list(run())
    with (DATA / "guard.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for group in ("within", "wider", "outside"):
        sub = [s for s in rows if s["group"] == group]
        print(
            group,
            *[
                sum(s[key] for s in sub)
                for key in ("count", "plain_wrong", "withheld", "guarded_wrong")
            ],
            min(float(s["worst_h"]) for s in sub),
            max(float(s["check_delta_h"]) for s in sub),
        )
