"""Predictions from a nominal trajectory and its variations."""

import ctypes as ct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent
sys.path[1:1] = [
    str(PREVIOUS / k) for k in ("one-survivor", "hidden-directions", "three-body-directions")
]
import simulate


def sample(seed, count):
    rng = np.random.default_rng(seed)
    return np.column_stack(
        [
            rng.uniform(a, b, count)
            for a, b in [(0, 0.35), (0, 2 * np.pi), (-0.25, 0.25), (0.45, 1.60)]
        ]
    )


def cubic(grid, steps=4096, jobs=10):
    with tempfile.TemporaryDirectory() as d:
        lib = Path(d) / "var.so"
        subprocess.run(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-march=native",
                "-ffp-contract=off",
                "-fno-math-errno",
                "-fopenmp",
                "-fPIC",
                "-shared",
                str(ROOT / "variation.cpp"),
                "-o",
                str(lib),
            ],
            check=True,
        )
        f = ct.CDLL(str(lib)).trace_cubic
    f.argtypes = [ct.c_int, ct.c_int, simulate.BUFFER, ct.c_int, simulate.BUFFER]
    f.restype = None
    y = np.empty((len(grid), 4, 10))
    f(steps, jobs, np.ascontiguousarray(grid, dtype=float), len(grid), y)
    return y


def reduce(y):
    J = y[..., 2:6].reshape(*y.shape[:-1], 2, 2)
    T = y[..., 6:]
    v = np.stack([T[..., 0] + T[..., 2], T[..., 1] + T[..., 3]], axis=-1)
    mag = np.linalg.norm(v, axis=-1)
    angle = np.arctan2(v[..., 1], v[..., 0])
    a, b = np.cos(angle), np.sin(angle)
    ideal = mag[..., None] * np.stack([a**3, a * a * b, a * b * b, b**3], axis=-1)

    def norm(q):
        return np.sqrt((q**2) @ np.array([1.0, 3.0, 3.0, 1.0]))

    err = norm(T - ideal) / np.maximum(norm(T), 1e-300)
    _, s, vh = np.linalg.svd(J)
    fast = np.arctan2(vh[..., 0, 1], vh[..., 0, 0])
    return angle, mag, err, fast, s[..., 0]


def limits(angle, n, shift=0.0):
    assert n % 4 == 0 and n >= 8
    h = np.pi / n
    d = np.abs((angle - 2 * h * shift + h) % (2 * h) - h)
    e = np.minimum(d, h - d)
    orig = 2 / (np.cos(d) * np.cos(2 * e))
    with np.errstate(divide="ignore"):
        fold = 1 / (np.sin(np.pi / 4 + d) * np.sin(e) * np.sin(np.pi / 4 - e))
    return orig, fold


def projection(angle, n, shift=0.0):
    return np.argsort(np.cos(2 * np.pi * (np.arange(n) + shift) / n - angle))


def panel(tag):
    if tag == "old":
        return np.vstack([simulate.GRID, sample(26001226, 128)]), simulate.R, 512
    if tag == "new":
        return sample(26001228, 128), simulate.R, 512
    assert tag == "stress"
    grid = sample(26001229, 64)
    grid[:, 0] *= 0.55 / 0.35
    return grid, np.array([0.02, 0.05, 0.1]), 256


def order_score(tensor, r, n, shift=0.0):
    """Exact original-order test on the full quadratic model in O(n) angular work."""
    theta = 2 * np.pi * (np.arange(n // 2) + shift) / n
    x, y = np.cos(theta), np.sin(theta)
    a, b, c, d = tensor
    # M = T(u,.,.) for u=(x,y), q=(-y,x)
    p = x * a + y * b
    z = x * b + y * c
    t = x * c + y * d
    A = (t - p) * x * y + z * (x * x - y * y)  # M[u,q]
    B = 0.5 * ((t - p) * (x * x - y * y) - 4 * z * x * y)  # (M[q,q]-M[u,u])/2
    delta = np.arctan2(B, A) % np.pi
    step = 2 * np.pi / n
    j = np.clip(np.rint(delta / step), 1, n // 2 - 1)
    # At an excluded endpoint the closest allowed direction is one grid step inward.
    return r * np.max(abs(A * np.cos(j * step) + B * np.sin(j * step)))
