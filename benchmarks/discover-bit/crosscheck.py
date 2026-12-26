"""Independent integration in eccentric anomaly, plus a fresh test after calibration."""

import csv
import json
from math import cos, hypot, pi, sin

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from calibrate import integer_factors
from evaluate import challenge, save
from net import score
from world import DATA, NOISE, H, R, Z, cases


def measured(e, phase, label, c, lag, t):
    theta = (label + 0.5) * 2 * pi / 256
    x0 = R * cos(theta)
    side = 1 if x0 > 0 else -1
    y = np.array([x0 + c * H / 20, R * sin(theta)])

    def anomaly(u):
        return brentq(lambda a: a - e * (sin(phase + a) - sin(phase)) - u, 0, 2 * pi, xtol=1e-17)

    split = anomaly(t / 2 + lag)
    stop = anomaly(t + lag)
    for a, b, corr in [(0, split, side * 0.001), (split, stop, -side * 0.001)]:

        def f(alpha, y, eta=corr):
            rate = 1 - e * cos(phase + alpha)
            z = Z + y[0]
            return [rate * y[1], -rate * (1 + eta) * z / (z * z + rate * rate / 4) ** 1.5]

        sol = solve_ivp(
            f, (a, b), y, method="DOP853", atol=[1e-19, 1e-16], rtol=5e-14, max_step=(b - a) / 6
        )
        assert sol.success
        y = sol.y[:, -1]
    return (y[0] - t * y[1] / 2) / hypot(1, t / 2) / H - side * 0.25


def compare():
    with (DATA / "hardest.csv").open() as f:
        rows = list(csv.DictReader(f))
    rows.append(
        {
            "panel": "constructed",
            "time": ".0095",
            "rule": "rank2",
            "index": -1,
            "label": 64,
            "centre_sign": 1,
            "clock_sign": -1,
            "e": ".0214",
            "phase": "-.0581",
            "bit": 1,
            "shift": -0.0144170929,
        }
    )
    out = []
    for row in rows:
        t = float(row["time"])
        dt = {0.0094: 1e-8, 0.0095: 5e-9, 0.00952: 3e-10}[t] * int(row["clock_sign"])
        measured_h = measured(
            float(row["e"]), float(row["phase"]), int(row["label"]), int(row["centre_sign"]), dt, t
        )
        gap = abs(measured_h - float(row.get("measured_h", measured_h)))
        assert gap < 1e-8
        margin = (measured_h - float(row["shift"])) * (
            1 if cos((int(row["label"]) + 0.5) * pi / 128) > 0 else -1
        )
        if "margin_h" in row:
            assert (float(row["margin_h"]) > 0) == (margin > 0)
        else:
            assert margin < 0
        out.append(
            {
                "panel": row["panel"],
                "time": t,
                "rule": row["rule"],
                "observed_h": f"{measured_h:.12g}",
                "margin_h": f"{margin:.12g}",
                "delta_h": f"{gap:.4g}" if row["panel"] != "constructed" else "",
            }
        )
    print("max solver change", max(float(r["delta_h"]) for r in out[:-1]))
    save("integrations", out)


def fresh():
    models = json.loads((DATA / "models.json").read_text())
    q = models["compact"]
    W = integer_factors(q)
    settings = json.loads((DATA / "cuts.json").read_text())
    data = []
    for k in range(2):
        x, e, p = cases(4096, 26001264 + k, edge=bool(k))
        value = abs(x @ W.T)
        assert np.max(abs(score(x, q) - (np.sum(value**2, axis=1) - 2))) < 1.0e-13
        radius = abs(W).sum(1) * NOISE
        low = (np.maximum(value - radius, 0.0) ** 2).sum(1) - 2
        high = ((value + radius) ** 2).sum(1) - 2
        for t in sorted({item["time"] for item in settings}):
            tasks = [a for a in settings if a["time"] == t]
            z, y, *_ = challenge(e, p, t, tasks[0]["clock"])
            for item in tasks:
                gap = np.full_like(z, np.inf)
                clean = y * (
                    z - np.array(item["thresholds"])[np.searchsorted(item["cuts"], score(x, q))]
                )
                for left, right, m in zip(
                    [-np.inf, *item["cuts"]], [*item["cuts"], np.inf], item["thresholds"]
                ):
                    gap = np.minimum(
                        gap, np.where((left <= high) & (right >= low), y * (z - m), np.inf)
                    )
                assert np.all(np.isfinite(gap))
                data.append(
                    {
                        "time": t,
                        "orbits": len(x),
                        "at_limit": k,
                        "states": item["messages"],
                        "count": gap.size,
                        "clean_wrong": int((clean <= 0).sum()),
                        "worst_wrong": int((gap <= 0).sum()),
                        "minimum_h": f"{gap.min():.10f}",
                    }
                )
    save("fresh", data)


if __name__ == "__main__":
    compare()
    fresh()
