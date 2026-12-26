"""Shared mechanics. Model coefficients scale the force, or change the orbit."""

import ctypes as ct
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
sys.path.insert(1, str(HERE.parent / "predicting-robustness"))
from physical import D, i, margin, physics
from predict import STOPS, diameters, options


def inputs(tag):
    # Mutually disjoint seeds, same ranges as the preceding study.
    seed, nc, n, d, wide = {
        "pilot": (26001242, 16, 512, 0.19, False),
        "stress": (26001243, 16, 256, 0.19, True),
        "new": (26001244, 64, 512, 0.31, False),
        "wide": (26001245, 64, 256, 0.31, True),
    }[tag]
    g = physics.sample(seed, nc)
    rr = physics.simulate.R
    if wide:
        g[:, 0] *= 0.55 / 0.35
        rr = np.array([0.02, 0.05, 0.10])
    return g, rr, n, d


# Coefficients are a,b (near and far from the plane), cosine and sine
# of the instantaneous mean anomaly, and eccentricity change per 1-e.
CORNERS = {
    "base": (0, 0, 0, 0, 0),
    "strong": (1, 1, 0, 0, 0),
    "weak": (-1, -1, 0, 0, 0),
    "inner": (1, -1, 0, 0, 0),
    "outer": (-1, 1, 0, 0, 0),
}
INTERIOR = {
    "near+": (1, 0, 0, 0, 0),
    "near-": (-1, 0, 0, 0, 0),
    "far+": (0, 1, 0, 0, 0),
    "far-": (0, -1, 0, 0, 0),
    "mix+": (0.35, -0.65, 0, 0, 0),
    "mix-": (-0.35, 0.65, 0, 0, 0),
}
PERIODIC = {
    "cos+": (0, 0, 1, 0, 0),
    "cos-": (0, 0, -1, 0, 0),
    "sin+": (0, 0, 0, 1, 0),
    "sin-": (0, 0, 0, -1, 0),
}
ORBIT = {"ecc+": (0, 0, 0, 0, 0.25), "ecc-": (0, 0, 0, 0, -0.25)}

KNOWN = CORNERS | PERIODIC | ORBIT
EXTRA = {
    "shift+": (0, 0, 0.6, 0.8, 0),
    "shift-": (0, 0, -0.6, -0.8, 0),
    "double+": (0, 0, 0, 0, 0, 1),
    "double-": (0, 0, 0, 0, 0, -1),
    "curve+": (0, 0, 0, 0, 0, 0, 0, 1),
    "curve-": (0, 0, 0, 0, 0, 0, 0, -1),
}
ALL = KNOWN | INTERIOR | EXTRA


@lru_cache(None)
def native():
    with tempfile.TemporaryDirectory() as td:
        lib = Path(td) / "motions.so"
        subprocess.run(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-fno-math-errno",
                "-march=native",
                "-ffp-contract=off",
                "-shared",
                "-fPIC",
                "-fopenmp",
                str(HERE / "flow.cpp"),
                "-o",
                str(lib),
            ],
            check=True,
        )
        model = ct.CDLL(str(lib))
    model.bodies.argtypes = [i, i, i, ct.c_double, D, i, D, i, D, i, D]
    model.bodies.restype = None
    return model


def simulate(cfg, cases, delta, steps=1024, jobs=14):
    g, rr, n, d = cfg
    params = np.array([list(row) + [0.0] * (8 - len(row)) for row in cases.values()], float) * delta
    assert np.all((g[:, 0, None] + params[:, 4] * (1.0 - g[:, 0, None])) >= 0.0)
    z = np.empty((len(g), len(rr), 4, len(params), n, 2))
    native().bodies(steps, jobs, n, d, g, len(g), rr, len(rr), params, len(params), z)
    assert np.isfinite(z).all()
    return z.reshape(-1, len(params), n, 2)


def keys(cfg):
    g, rr, _n, _d = cfg
    return [
        {"centre": i, "radius": r, "periods": t} for i in range(len(g)) for r in rr for t in STOPS
    ]


def labels(cfg, nominal, jobs=14, steps=1024):
    g, rr, n, d = cfg
    raw = physics.cubic(g, steps=steps, jobs=jobs)
    J = raw[:, :, 2:6].reshape(len(g), 4, 2, 2)
    v = np.linalg.svd(J)[2]
    fast = np.arctan2(v[:, :, 0, 1], v[:, :, 0, 0]) * n / (2 * np.pi) - d
    result = []
    for a, z in zip(np.repeat(fast[:, None, :], len(rr), axis=1).ravel(), nominal, strict=True):
        b = int(np.ceil(a - n / 4))
        ids = diameters(b, round(a), n, 1)
        (_, s, _), _ = options(z[ids], b)
        result.append(s % (n // 2))
    return result


def split(n, s):
    yes = s + np.arange(n // 2)
    return yes, (yes + n // 2) % n


def radius(z, s):
    n = len(z)
    a, b = split(n, s)
    return margin(z, a, b)


def pooled(z, s):
    k, n, _ = z.shape
    a, b = split(n, s)
    ix = n * np.arange(k)[:, None]
    return margin(z.reshape(-1, 2), (a + ix).ravel(), (b + ix).ravel())


def extremes(z, s, w):
    y = z @ w
    a, b = split(z.shape[1], s)
    return y[:, b].max(axis=1), y[:, a].min(axis=1)


def calibrate(lo, hi, z):
    fn = native().calibrate
    fn.argtypes = [D, D, D, i, i, D]
    fn.restype = None
    refs = np.ascontiguousarray(z.reshape(len(z), -1).T)
    out = np.empty((len(refs), 3))
    fn(np.ascontiguousarray(lo), np.ascontiguousarray(hi), refs, len(z), len(refs), out)
    return out


def optimal(lo, hi, clouds):
    candidates = calibrate(lo, hi, clouds)
    ref = int(np.argmax(candidates[:, 0]))
    gap, gain, cut = candidates[ref]
    return ref, gap, gain, cut


def blocks(cfg, steps=1024, jobs=14):
    g, rr, n, d = cfg
    assert steps % 4 == 0
    out = np.empty((len(g) * len(rr), 32, n, 2, 3))
    fn = native().linearise
    fn.argtypes = [i, i, i, ct.c_double, D, i, D, i, D]
    fn.restype = None
    fn(steps, jobs, n, d, g, len(g), rr, len(rr), out)
    assert np.isfinite(out).all()
    return out


def response(maps, w):
    t, n = maps.shape[:2]
    result = np.empty((n, t))
    direction = np.broadcast_to(w, (n, 2))
    for q in reversed(range(t)):
        step = np.einsum("ij,ijk->ik", direction, maps[q])
        result[:, q] = step[:, 2]
        direction = step[:, :2]
    return result


def offsets(y, dx, s):
    n, t = dx.shape
    out = np.empty((n, 2))
    fn = native().offsets
    fn.argtypes = [D, D, i, i, i, D]
    fn.restype = None
    fn(np.ascontiguousarray(y), np.ascontiguousarray(dx), n, t, s, out)
    return out.T


def histories(cfg, errors, steps=2048, jobs=14):
    g, rr, n, d = cfg
    assert errors.shape == (len(g) * len(rr) * 4, 32) and steps % 4 == 0
    out = np.empty((len(errors), n, 2))
    fn = native().histories
    fn.argtypes = [i, i, i, ct.c_double, D, i, D, i, D, D]
    fn.restype = None
    fn(steps, jobs, n, d, g, len(g), rr, len(rr), np.ascontiguousarray(errors), out)
    assert np.isfinite(out).all()
    return out
