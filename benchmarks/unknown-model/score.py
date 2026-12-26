"""Test the recorded protocols on simulated flights. Integrate height relative to Z."""

import csv
import itertools
from functools import partial
from math import hypot

import numpy as np
from scipy.integrate import solve_ivp

from physics import DATA, A, B, F, G, H, J, K, N, R, Z


def position_law(x, side, tau, b):
    z = Z + x
    return np.clip(z / 0.30, -1.0, 1.0) * (
        -G + side * np.clip(b + K * (Z - np.abs(z) - G * tau * tau / 6), -B, B)
    )


def fields(p):
    yield "gravity", "position", lambda t, x: -(Z + x) / (0.25 + (Z + x) ** 2) ** 1.5, []
    yield "linear", "position", lambda t, x: -F * (1 + x / Z), []
    knots = np.linspace(-0.00025, 0.00025, 41)
    with (DATA / "laws.csv").open() as source:
        for row in csv.DictReader(source):
            slopes = np.array([float(row[f"slope_{j}"]) for j in range(40)])
            assert abs(slopes).max() <= K
            knots_y = np.r_[0.0, np.cumsum(slopes * np.diff(knots))]
            levels = knots_y - knots_y[20] + float(row["central_acceleration"])
            assert levels.min() >= -2 and levels.max() <= -1
            yield row["law"], "position", lambda t, x, ys=levels: np.interp(x, knots, ys), []
    for side, sgn in [(1, "plus"), (-1, "minus")]:
        force = partial(position_law, side=side, tau=p["position_contact"], b=p["position_b"])
        yield "clipped_" + sgn, "position", lambda t, x, f=force: f(x), []
        tau = p["rate_contact"]
        b = p["rate_b"]
        yield (
            "ramp_" + sgn,
            "rate",
            lambda t, x, s=side, b=b, tau=tau: -F + s * (b + J * (min(t, tau) - tau / 2)),
            [tau],
        )
        yield (
            "fast_" + sgn,
            "outside",
            lambda t, x, s=side: -F + s * p["fast_rate"] * (t - p["time"] / 2),
            [],
        )


def flights(p):
    j = np.arange(N * 2) % N
    offsets = np.repeat([-1, 1], N)
    theta = 2 * np.pi * (j + 0.5) / N
    x = R * np.cos(theta)
    return offsets, np.sign(x), x + offsets * p["centre_fraction"] * H, R * np.sin(theta)


def segments(end, ell, cuts):
    switch = end - ell
    points = sorted(set([0.0, switch, end] + [q for q in cuts if 0 < q < end]))
    for a, b in itertools.pairwise(points):
        yield a, b, (-A if b <= switch else A)


def simulate(p, field, end, cuts, steps):
    _offsets, labels, x, v = flights(p)
    for a, b, amp in segments(end, p["tilt"], cuts):
        n = int(np.ceil((b - a) / end * steps))
        dt = (b - a) / n
        disturbance = amp * labels
        for j in range(n):
            t = a + j * dt
            k1 = field(t, x) + disturbance
            v2 = v + k1 * dt / 2
            k2 = field(t + dt / 2, x + v * dt / 2) + disturbance
            v3 = v + k2 * dt / 2
            k3 = field(t + dt / 2, x + v2 * dt / 2) + disturbance
            v4 = v + k3 * dt
            k4 = field(t + dt, x + v3 * dt) + disturbance
            x = x + dt / 6 * (v + 2 * (v2 + v3) + v4)
            v = v + dt / 6 * (k1 + 2 * (k2 + k3) + k4)
    return x, v


def adaptive(p, field, end, cuts, idx):
    _offsets, labels, x, v = flights(p)
    state = np.array([x[idx], v[idx]])
    for a, b, amp in segments(end, p["tilt"], cuts):
        sol = solve_ivp(
            lambda u, y, amp=amp: [y[1], field(u, y[0]) + amp * labels[idx]],
            (a, b),
            state,
            method="DOP853",
            rtol=3e-13,
            atol=[2e-19, 1e-16],
            max_step=end / 20,
        )
        assert sol.success
        state = sol.y[:, -1]
    return state


def scores(p, x, v, labels, nominal=False):
    # Apply the saved rounded comparator. Algebraically centre the difference first.
    key = "nominal_" if nominal else ""
    ell = p[key + "tilt"]
    normal = hypot(1, ell)
    excess = (x - ell * v) / normal + (Z / normal - p[key + "threshold"])
    return labels * excess / H - p["error_fraction"]


def records():
    with (DATA / "protocols.csv").open() as file:
        for row in csv.DictReader(file):
            p = {k: float(v) for k, v in row.items()}
            offsets, labels, _, _ = flights(p)
            for name, group, field, cuts in fields(p):
                for shift in (-1, 0, 1):
                    end = p["time"] + shift * p["clock"]
                    cx, cv = simulate(p, field, end, cuts, 128)
                    x, v = simulate(p, field, end, cuts, 256)
                    values = scores(p, x, v, labels)
                    baseline = scores(p, x, v, labels, True)
                    diff = max(
                        np.max(abs(scores(p, cx, cv, labels) - values)),
                        np.max(abs(scores(p, cx, cv, labels, True) - baseline)),
                    )
                    assert np.array_equal(values <= 0, scores(p, cx, cv, labels) <= 0)
                    assert np.array_equal(baseline <= 0, scores(p, cx, cv, labels, True) <= 0)
                    q = int(np.argmin(values))
                    bx, bv = adaptive(p, field, end, cuts, q)
                    agree = abs(scores(p, bx, bv, labels[q]) - values[q])
                    if group != "outside":
                        assert values[q] >= p[group + "_bound"] - 2e-7
                    yield {
                        "d": row["centre_fraction"],
                        "law": name,
                        "group": group,
                        "clock_step": shift,
                        "count": len(labels),
                        "failed": int((values <= 0).sum()),
                        "nominal_failed": int((baseline <= 0).sum()),
                        "min_h": f"{values[q]:.10f}",
                        "nearest_label": q % N,
                        "centre_sign": offsets[q],
                        "grid_diff_h": f"{diff:.3g}",
                        "solver_diff_h": f"{agree:.3g}",
                        "closest_to_zero_h": f"{np.min(abs(values)):.8f}",
                        "nominal_closest_to_zero_h": f"{np.min(abs(baseline)):.8f}",
                    }


def summary(rows):
    assert len(rows) == 2 * 72 * 3
    print("Max grid change (h)", max(float(s["grid_diff_h"]) for s in rows))
    print("Max discrepancy (h)", max(float(s["solver_diff_h"]) for s in rows))
    for key in ("closest_to_zero_h", "nominal_closest_to_zero_h"):
        print(key, min(float(s[key]) for s in rows))
    for d in ("0.25", "0.05"):
        for name in ["gravity", "linear", "new", "clipped", "ramp", "within", "fast"]:
            sub = [
                r
                for r in rows
                if r["d"] == d
                and (r["group"] != "outside" if name == "within" else r["law"].startswith(name))
            ]
            print(
                d,
                name,
                *[sum(int(s[key]) for s in sub) for key in ("count", "failed", "nominal_failed")],
                min(float(s["min_h"]) for s in sub),
            )


if __name__ == "__main__":
    data = list(records())
    summary(data)
    with (DATA / "scores.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=data[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
