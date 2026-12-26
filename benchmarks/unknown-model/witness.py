"""Check explicit histories by reintegration, including the two unequal-model examples."""

import csv
from math import hypot

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from physics import DATA, A, B, F, G, H, J, K, P, U, Z, contact, design, offsets
from score import position_law


def candidates():
    for d in [0, 0.05, 0.10, 0.125, 0.25]:
        for k in [0, 0.125, 0.25]:
            for cap in (0, 0.00025, 0.0005, 0.001, 0.00125, 0.0013, 0.4):
                yield "constant", d, k, cap
            yield "rate", d, k, 0
            yield "witness", d, k, 0
    for kind in ["sharp_rate", "two_rates", "position_rate"]:
        yield kind, 0.05, 0.25, 0


def audit(kind, d, k, cap):
    special = kind in ("sharp_rate", "two_rates", "position_rate")
    if special:
        t, ell = 0.0094, 0.0047
    else:
        t, ell = contact(d, k, kind, cap)
    n = hypot(1, ell)
    b = min(U / t - k * H / (2 * hypot(1, t / 2)), cap if kind == "constant" else 0.4)
    if not special:
        assert offsets(t, d, k, kind, cap) == (ell, b)
    jstar = 12 * design(t, d, k, "flat")[0] * n / t**3
    g1 = G - B - A
    central = G if kind in ("witness", "position_rate") else F
    # Model offsets along each early path, alpha*(u-t/2) + beta*(u^2/2-t^2/6).
    alpha, beta = 0.0, 0.0
    neg_alpha, neg_beta = 0.0, 0.0
    if kind == "rate":
        alpha = neg_alpha = J
    if kind == "witness":
        beta = neg_beta = K * G
    if kind == "sharp_rate":
        alpha = neg_alpha = jstar
    if kind == "two_rates":
        alpha, neg_alpha = J, 2 * jstar - J
    if kind == "position_rate":
        alpha, beta, neg_alpha = K * U, K * g1, 2 * jstar - K * (U + g1 * t / 2)
    split = t - ell
    amplitude = A - K * H if kind == "witness" else A

    def path(u, s):
        # position measured from Z
        a, c = (alpha, beta) if s > 0 else (neg_alpha, neg_beta)
        x = (
            (1 - d) * H
            - U * u
            + b * u**2 / 2
            + a * (u**3 / 6 - t * u**2 / 4)
            + c * (u**4 / 24 - t * t * u**2 / 12)
        )
        x += amplitude * (-(u**2) / 2 + np.maximum(0.0, u - split) ** 2)
        v = -U + b * u + a * (u**2 / 2 - t * u / 2) + c * (u**3 / 6 - t * t * u / 6)
        v += amplitude * (-u + 2 * np.maximum(0.0, u - split))
        return -central * u * u / 2 + s * x, -central * u + s * v

    def along(u, s):
        a, c = (alpha, beta) if s > 0 else (neg_alpha, neg_beta)
        return -central + s * (b + a * (u - t / 2) + c * (u * u / 2 - t * t / 6))

    def mean_force(x):
        if kind == "two_rates":
            return (along(t, 1) + along(t, -1)) / 2
        return -G * np.clip((Z + x) / 0.3, -1.0, 1.0) if kind == "witness" else -central

    def inverse(x):
        if x >= path(0.0, 1)[0]:
            return 0.0
        if x <= path(t, 1)[0]:
            return t
        return brentq(lambda u: path(u, 1)[0] - x, 0, t, xtol=1e-18)

    def law(u, x, s):
        if kind == "witness":
            return position_law(x, s, t, b)
        if kind == "position_rate" and s == 1:
            return (
                along(np.vectorize(inverse, otypes=[float])(x), s)
                if np.ndim(x)
                else along(inverse(x), s)
            )
        return along(np.minimum(u, t), s)

    def drive(u, s, sign):
        corr = K * (path(u, 1)[0] - path(u, -1)[0]) / 2 if kind == "witness" else 0.0
        return corr + s * sign * amplitude

    def pair(s):
        state = path(0.0, s)
        for a, z, sign in [(0.0, split, -1), (split, t, 1)]:
            sol = solve_ivp(
                lambda u, y, sign=sign: [y[1], law(u, y[0], s) + drive(u, s, sign)],
                (a, z),
                state,
                method="DOP853",
                rtol=5e-14,
                atol=[1e-19, 1e-17],
                max_step=t / 16,
            )
            assert sol.success
            state = sol.y[:, -1]
        return state

    plus, minus = pair(1), pair(-1)
    target = k * H * np.array([1, -ell]) / n
    contact_error = np.linalg.norm((plus - minus) / 2 - target) / H
    analytic_error = np.linalg.norm((np.subtract(path(t, 1), path(t, -1))) / 2 - target) / H
    assert contact_error < 1e-8 and analytic_error < 1e-9
    samples = np.linspace(0, t, 2049)
    peak = max(np.max(abs(drive(samples, s, np.where(samples < split, -1, 1)))) for s in [-1, 1])
    if kind == "position_rate":
        speeds = -path(samples, 1)[1]
        assert np.min(speeds - (U + g1 * samples)) >= -1e-16
        assert np.max(abs(law(samples, path(samples, 1)[0], 1) - along(samples, 1))) < 1e-14
    # Reconstruct both required disturbances along the common continuation.
    m0 = np.add(path(t, 1), path(t, -1)) / 2
    elapsed = np.linspace(0, 2 * np.pi - t, 4097)
    if kind == "witness":
        sol = solve_ivp(
            lambda u, y: [y[1], mean_force(y[0])],
            (0, elapsed[-1]),
            m0,
            method="DOP853",
            rtol=2e-12,
            atol=1e-14,
            t_eval=elapsed,
            max_step=0.025,
        )
        assert sol.success
        m = sol.y[0]
    else:
        m = m0[0] + elapsed * m0[1] - central * elapsed**2 / 2
    x = np.minimum(elapsed / P, 1.0)
    c = P * ell
    initial = k * H / n
    y = initial * (1 - x) ** 2 * (1 + (2 - c) * x)
    v = initial / P * (1 - x) * (-c - 3 * (2 - c) * x)
    acc = initial / P**2 * (2 * (-3 + 2 * c) + 6 * (2 - c) * x) * (elapsed < P)
    norm = np.hypot(y, v)
    assert norm[-1] == 0 and norm.max() <= k * H + 1e-20 and np.max(np.diff(norm)) <= 1e-20
    required = max(
        np.max(abs(mean_force(m) + s * acc - law(t + elapsed, m + s * y, s))) for s in (1, -1)
    )
    assert peak <= A + 1e-16 and required < A, (kind, peak, required, A)
    return {
        "case": kind,
        "d": d,
        "k": k,
        "prior": cap if kind == "constant" else "",
        "time": f"{t:.15f}",
        "tilt": f"{ell:.15f}",
        "offset": f"{b:.14f}",
        "contact_error_h": f"{contact_error:.3g}",
        "early_fraction": f"{peak / A:.10f}",
        "tail_fraction": f"{required / A:.10f}",
        "max_later_half_gap_h": f"{norm.max() / H:.9f}",
        "terminal_half_gap_h": f"{norm[-1] / H:.9f}",
    }


if __name__ == "__main__":
    rows = [audit(*params) for params in candidates()]
    with (DATA / "contacts.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), "pairs")
    for key in ["contact_error_h", "early_fraction", "tail_fraction", "terminal_half_gap_h"]:
        print(key, max(float(row[key]) for row in rows))
