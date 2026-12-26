"""Solve the exact finite contact equations numerically. See contact.md."""

import argparse
from math import cos, hypot, pi, sin, sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root as solve

N = 256
H = 1.0e-5 * sin(pi / N)
U = 1.0e-5 * cos(pi / N)
CENTRE = 1 / sqrt(8)
D = 0.001
A = 8 * D / (3 * sqrt(3))


def trajectory(t, l, switch, sgn, step):
    # Carry the central state, relative motion and the response to a
    # unit velocity impulse at the switch. Relative motion is in units of H.
    Y = np.array([CENTRE, 0.0, sgn, -sgn * U / H, 0.0, 0.0])
    for a, b, eta in ((0.0, switch, sgn * D), (switch, t, -sgn * D)):

        def rhs(_, y, eta=eta):
            z, v, x, u, j, k = y
            q = z + H * x
            m, n = sqrt(0.25 + z * z), sqrt(0.25 + q * q)
            slope = (-1 + z * (q + z) * (n * n + n * m + m * m) / ((n + m) * m**3)) / n**3
            g = (2 * q * q - 0.25) / n**5
            return v, -z / m**3, u, slope * x - eta * q / n**3 / H, k, (1 + eta) * g * j

        if a == switch:
            Y[-1] = 1.0
        ans = solve_ivp(
            rhs, (a, b), Y, method="DOP853", max_step=step, rtol=3.0e-14, atol=1.0e-15, t_eval=[b]
        )
        assert ans.success
        Y = ans.y[:, -1]
    return Y[2:4], Y[-2] - l * Y[-1], Y[:2]


def contact(fraction=0.25, step=0.002):
    def equations(values, detail=False):
        t, l, a, b = values
        plus, p, base = trajectory(t, l, a, 1, step)
        minus, q, _ = trajectory(t, l, b, -1, step)
        half = (plus - minus) / 2
        if detail:
            w = np.array([1.0, -l]) / hypot(1, l)
            return w, w @ (base + H * (plus + minus) / 2.0)
        return np.array(
            [
                p / 0.01,
                q / 0.01,
                half[0] - fraction / hypot(1, l),
                0.01 * (half[1] + l * fraction / hypot(1, l)),
            ]
        )

    s = U / A
    t = sqrt(2 * s * s + 4 * (1 - fraction) * H / A) - s
    l = 0.5 * (t + s)
    result = solve(equations, [t, l, t - l, t - l], tol=1e-12)
    t, l, a, b = result.x
    assert max(abs(result.fun)) < 2e-12 and 0 < min(a, b) <= max(a, b) < t
    assert 0 < l < t - 1e-5 and 0.0066 < t < 0.014
    w, threshold = equations(result.x, True)
    return np.array([t, l, a, b, *w, threshold])


def tests():
    from bounds import R, h, inner, outer, root

    for ratio in (0.0, 0.1, 0.25, 0.4, 0.5, 0.6, 0.7):
        x = contact(ratio)
        z = contact(ratio, 0.00025)
        assert np.max(abs(x - z)) < 1.0e-13
        eps = R(str(ratio)) * h
        assert root(outer, eps) < R(str(x[0])) < root(inner, eps)
        print(f"{ratio:.2f}", " ".join(f"{v:.15g}" for v in x))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fraction", type=float, default=0.25)
    cli.add_argument("--test", action="store_true")
    args = cli.parse_args()
    if not __debug__ or not 0 <= args.fraction <= 0.7:
        cli.error("Enable assertions and choose a fraction between 0 and .70.")
    print("Numerical contact only. Use instrument.py to schedule strictly before contact.")
    print("Time, tilt, positive switch, negative switch, weight on z, weight on v, midpoint")
    if args.test:
        tests()
    else:
        print(" ".join(f"{v:.15g}" for v in contact(args.fraction)))
