"""Independent directions and a maximum margin calculator in the benchmark's units."""

import ctypes as ct
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path[1:1] = [str(ROOT.parent / name) for name in ("physics-of-order", "curvature-resolution")]
import physics

D = physics.simulate.BUFFER
I = np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
i = ct.c_int


@lru_cache(None)
def native():
    with tempfile.TemporaryDirectory() as td:
        lib = Path(td) / "orbit.so"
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
                str(ROOT / "model.cpp"),
                str(ROOT / "support.cpp"),
                "-o",
                str(lib),
            ],
            check=True,
        )
        model = ct.CDLL(str(lib))
    model.rays.argtypes = [i, i, D, i, D, i, D, i, D]
    model.rays.restype = None
    model.variations.argtypes = [i, i, D, i, D, i, D]
    model.variations.restype = None
    model.distance_half.argtypes = [D, I, i, i, D]
    model.distance_half.restype = ct.c_double
    return model


def rays(grid, angles, rr, steps=2048, jobs=8):
    assert grid.shape == (len(grid), 4) and angles.shape[:2] == (len(grid), 4)
    out = np.empty((len(grid), 4, len(rr), angles.shape[-1], 2))
    native().rays(
        steps,
        jobs,
        grid,
        len(grid),
        np.ascontiguousarray(angles, float),
        angles.shape[-1],
        rr,
        len(rr),
        out,
    )
    assert np.isfinite(out).all()
    return out


def variation(grid, angles, steps=2048, jobs=8):
    assert grid.shape == (len(grid), 4) and angles.shape[:2] == (len(grid), 4)
    out = np.empty((*angles.shape, 6, 2))
    native().variations(
        steps, jobs, grid, len(grid), np.ascontiguousarray(angles, float), angles.shape[-1], out
    )
    assert np.isfinite(out).all()
    return out


def margin(z, yes, no):
    ids = np.concatenate((yes, no)).astype(np.int32)
    assert z.ndim == 2 and z.shape[1] == 2 and min(len(yes), len(no)) >= 2
    assert ids.min() >= 0 and ids.max() < len(z)
    axis = np.empty(2)
    value = native().distance_half(z, ids, len(yes), len(ids), axis)
    return value, axis


def check_direction(z, yes, no, axis):
    projection = (z - z[0]) @ axis
    return float(max(0.0, (min(projection[yes]) - max(projection[no])) / 2))


def inputs(tag):
    radius = physics.simulate.R
    if tag == "development":
        return (
            np.vstack((physics.sample(26001228, 128), physics.sample(26001231, 80))),
            radius,
            512,
            0.0,
        )
    if tag == "fresh":
        return physics.sample(26001237, 128), radius, 512, 0.0
    if tag == "check":
        return physics.sample(26001239, 128), radius, 512, 0.19
    if tag == "challenge":
        grid = physics.sample(26001240, 128)
        grid[:, 0] *= 0.55 / 0.35
        return grid, np.array([0.02, 0.05, 0.10]), 256, 0.19
    assert tag == "wide"
    g = physics.sample(26001238, 64)
    g[:, 0] *= 0.55 / 0.35
    return g, np.array([0.02, 0.05, 0.10]), 256, 0.375
