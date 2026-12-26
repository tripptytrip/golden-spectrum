"""Synthetic blind wiring and independent orbits. The learner only receives arrays."""

from math import cos, pi, sin, sqrt
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
Z = 1 / sqrt(8)
R = 1e-5
H = R * sin(pi / 256)
U = R * cos(pi / 256)
T = 0.0095
LIMIT = 0.0214
NOISE = 1.0e-5
WIRE = 26001254
TRAIN = 26001255
CAL = 26001256


def wiring(seed=WIRE):
    rng = np.random.default_rng(seed)
    return rng.permutation(16), rng.choice([-1, 1], 16)


def scene(rng, e, phi):
    """An oriented relative displacement and velocity, before the hidden change of frame."""
    n = len(e)
    angle = rng.uniform(0, 2 * pi, n)
    er = np.column_stack((np.cos(angle), np.sin(angle)))
    et = np.column_stack((-np.sin(angle), np.cos(angle))) * rng.choice([-1, 1], (n, 1))
    s = 1 - e * np.cos(phi)
    d = er * s[:, None]
    w = ((e * np.sin(phi))[:, None] * er + np.sqrt(1 - e * e)[:, None] * et) / s[:, None]
    centre = rng.uniform(-0.5, 0.5, (n, 2))
    boost = rng.uniform(-0.5, 0.5, (n, 2))
    return np.hstack((centre + d / 2, centre - d / 2, boost + w / 2, boost - w / 2))


def cases(n, seed, wire=WIRE, edge=False):
    rng = np.random.default_rng(seed)
    e, other_e = rng.uniform(0, LIMIT, (2, n))
    if edge:
        e[:] = LIMIT
        other_e[:] = LIMIT
    phase, other_phase = rng.uniform(0, 2 * pi, (2, n))
    raw = np.hstack((scene(rng, e, phase), scene(rng, other_e, other_phase)))
    perm, sign = wiring(wire)
    return raw[:, perm] * sign, e, phase


def readings(e, phase, s, x0, v0, t=T, clock=0.0, steps=10):
    """Extreme measurement errors for a fixed projection. All quantities broadcast."""
    dt = t / 2
    end = t + clock
    x, v, angle = np.broadcast_arrays(x0, v0, phase)

    def forces(angle, x, corr):
        a = (1 - e * np.cos(angle)) / 2
        z = Z + x
        return 1 / (2 * a), -z * (1 + corr) / (a * a + z * z) ** 1.5

    for length, eta in [(end - dt, 0.001 * s), (dt, -0.001 * s)]:
        step = length / steps
        for _ in range(steps):
            p1, k1 = forces(angle, x, eta)
            p2, k2 = forces(angle + step * p1 / 2, x + v * step / 2, eta)
            p3, k3 = forces(angle + step * p2 / 2, x + (v + k1 * step / 2) * step / 2, eta)
            p4, k4 = forces(angle + step * p3, x + (v + k2 * step / 2) * step, eta)
            x = x + step * v + step**2 * (k1 + k2 + k3) / 6
            v = v + step * (k1 + 2 * k2 + 2 * k3 + k4) / 6
            angle = angle + step * (p1 + 2 * p2 + 2 * p3 + p4) / 6
    return (x - dt * v) / (np.hypot(1, dt) * H) - s * 0.25


def training(n=8192, seed=TRAIN, wire=WIRE):
    x, e, p = cases(n, seed, wire)
    s = np.random.default_rng(seed + 100000).choice([-1, 1], n)
    z = readings(e, p, s, 0.95 * H * s, -U * s)
    return x, z, s


def calibration(n=4096, seed=CAL, wire=WIRE):
    x, e, p = cases(n, seed, wire)
    s = np.array([1, -1])[:, None]
    z = readings(e, p, s, 0.95 * H * s, -U * s)
    return x, z
