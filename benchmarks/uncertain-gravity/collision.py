"""Exhibit the two force laws from the continuous-family proof in theorem.md.

Numerical illustration only. The existence and separation proofs use bounds.
"""

import argparse

import numpy as np
from scipy.integrate import solve_ivp

from model import margin

W = np.sqrt(8.0)
T = 2 * np.pi * W
w = np.array([np.cos(T), -np.sin(T) / W])
R = np.array([[np.cos(T), -np.sin(T)], [np.sin(T), np.cos(T)]])


def integrate(p, h, r, a, b, sign, trace=None):
    # z and v/omega in units of r. The initial state is (p,h).
    p, h = np.broadcast_arrays(p, h)
    size = p.size
    x0 = np.r_[p.ravel(), h.ravel()]

    def rhs(t, x):
        z = x[:size]
        u = sign * (a + b * np.sin(2 * t))
        return np.r_[x[size:], -z * (1.0 + u) / (1.0 + 4 * (r * z) ** 2) ** 1.5]

    sol = solve_ivp(
        rhs,
        (0, T),
        x0,
        method="DOP853",
        rtol=5.0e-14,
        atol=4.0e-15,
        max_step=0.03,
        t_eval=[T] if trace is None else trace,
    )
    assert sol.success
    if trace is not None:
        return sol.y.T.reshape(len(trace), 2, size).transpose(0, 2, 1)
    return sol.y[:, -1].reshape(2, -1).T


def example(n=256, delta=0.001, r=1.0e-5):
    s, c = np.sin(np.pi / n), np.cos(np.pi / n)
    assert n >= 256 and n % 4 == 0 and 12 * delta <= s <= 13 * delta and r <= delta / 100
    g = 5 + c / W
    scale = 5 / g
    I, L = T / 2 - np.sin(2 * T) / 4, T / 4 - np.sin(4 * T) / 16
    a = b = 0.0
    for it in range(64):
        both = integrate(np.array([s, -s]), g, r, a, b, np.array([-1.0, 1.0]))
        D = R @ (both[0] - both[1]) * 0.5
        if np.linalg.norm(D) < 1.0e-13:
            break
        # The fixed point in the proof with the diagonal terms cancelled.
        a, b = a + D[0] / (g * I), b - D[1] / (g * L)
        assert 0 <= a <= 0.6 * delta and abs(b) <= 0.4 * delta
    assert np.linalg.norm(D) < 1.0e-12 and abs(a) + abs(b) <= delta
    theta = (np.arange(n) + 0.5) * (2 * np.pi / n)
    p = np.cos(theta)
    h = 5 + np.sin(theta) / W
    plus, minus = np.flatnonzero(p > 0), np.flatnonzero(p < 0)
    ref = n // 4 - 1

    def ring(sign):
        return np.ascontiguousarray(integrate(p, h, r, a, b, sign) * [1.0, W])

    nom = ring(0)
    r0 = margin(nom, plus, minus)[0]
    print("N, delta, r", n, delta, r)
    print("iterations, a, b, peak fractional change", it, a, b, abs(a) + abs(b))
    print("nominal radius and allowed per-reading error", r0 * r, 0.25 * r0 * r)
    print("weight and projection vector", scale, w)
    endpoints = []
    for sign, j in ((-1, ref), (1, ref + 1)):
        z = ring(sign)
        endpoints.append(r * z[j])
        measurement = z @ w
        decision = measurement - scale * measurement[ref] + scale * s
        clearance = (np.sign(p) * decision).min()
        guaranteed = clearance - (1 + scale) * np.linalg.norm(w) * r0 / 4
        assert guaranteed > delta
        print(
            "label, measured state, projected reference, noiseless score, worst signed clearance after noise",
            j,
            *(r * z[j]),
            r * measurement[ref],
            r * decision[j],
            r * guaranteed,
        )
    print(
        "separation between ambiguous observations in physical units",
        np.linalg.norm(endpoints[0] - endpoints[1]),
    )
    return n, a, b, r0


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--all", action="store_true")
    args = cli.parse_args()
    example()
    if args.all:
        for n in (260, 512, 1024, 2048):
            delta = np.sin(np.pi / n) / 12.5
            example(n, delta, delta / 100)
