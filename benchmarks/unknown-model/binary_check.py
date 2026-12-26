"""Nonlinear numerical check independent of the interval calculation in eccentric.py."""

import csv
from math import cos, hypot, pi, sin

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, root

from physics import DATA, H, U, Z


def orbit(t, side, x, method, terminal=False, adjust=None):
    phase = (1.212 if side > 0 else 5.086) + x
    y = [phase, side * 0.95 * H, -side * U]

    def rhs(u, y):
        anomaly, height, v = y
        a = (1 - 0.0214 * cos(anomaly)) / 2
        z = Z + height
        return 1 / (2 * a), v, -z * (1 + correction) / (a * a + z * z) ** 1.5

    parts = [(0, t / 2, 0.001 * side), (t / 2, t, -0.001 * side)]
    if adjust is not None:
        matrix = np.loadtxt(DATA / "fit.csv", delimiter=",").reshape((2, 12, 4))[int(side < 0)]
        controls = matrix @ np.array([1.0, x - 0.003, *adjust]) * 0.001
        angles = np.linspace(0.012, 2 * pi, 13)
        times = [a - 0.0214 * (sin(phase + a) - sin(phase)) for a in angles]
        parts.append((t, times[0], 0.0))
        parts.extend(zip(times, times[1:], controls))
    elif terminal:
        parts.append((t, 2 * pi, 0.0))
    for a, b, correction in parts:
        sol = solve_ivp(
            rhs,
            (a, b),
            y,
            method=method,
            rtol=5e-14,
            atol=[1e-15, 2e-19, 1e-17],
            max_step=(b - a) / (600 if b - a > 1 else 10),
        )
        assert sol.success
        y = sol.y[:, -1]
    return y[1:]


def evaluate(t):
    def relative(x, method="DOP853", terminal=False):
        return (orbit(t, 1, x, method, terminal) - orbit(t, -1, x, method, terminal)) / 2

    def direction(x):
        z, v = relative(x)
        return v + t * z / 2

    x = brentq(direction, -0.01, 0.02, xtol=1e-14)
    state = relative(x)
    check = relative(x, "RK45")
    later = relative(x, terminal=True)
    radius = hypot(*state) / H
    diff = hypot(*(check - state)) / H
    assert diff < 1e-8
    if t >= 0.0094:
        assert radius < 0.25
    else:
        assert radius > 0.25

    def terminal_gap(q, method="DOP853"):
        return orbit(t, 1, x, method, adjust=q) - orbit(t, -1, x, method, adjust=q)

    adjustment = root(terminal_gap, [0.0, 0.0], tol=1.0e-8).x
    assert max(abs(adjustment)) < 0.00022
    independent = terminal_gap(adjustment, method="RK45")
    assert hypot(*independent) < 1e-11
    return {
        "control_a": f"{adjustment[0]:.13g}",
        "control_b": f"{adjustment[1]:.13g}",
        "matched_terminal_distance": f"{hypot(*independent):.4g}",
        "time": f"{t:.8f}",
        "phase_shift": f"{x:.13f}",
        "half_distance_h": f"{radius:.12f}",
        "integrator_delta_h": f"{diff:.3g}",
        "terminal_distance_with_no_later_disturbance": f"{2 * hypot(*later):.10f}",
    }


if __name__ == "__main__":
    rows = [
        evaluate(t)
        for t in (
            0.00939,
            0.0093996,
            0.0094,
            0.0094002,
            0.009402,
            0.00941,
            0.0095,
            0.010,
            0.011,
            0.011491,
        )
    ]
    with (DATA / "binaries.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
