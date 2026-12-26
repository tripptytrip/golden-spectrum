"""Generate deterministic trajectory ensembles and tangent maps."""

import ctypes as ct
import subprocess
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
R = np.array([1.0e-5, 0.002, 0.02])
ECC = [0.0, 0.1, 0.2, 0.35]
GRID = np.array(
    [[e, p, 0.0, 0.45 + 0.05 * k] for e in ECC for p in [0.0, np.pi] for k in range(24)]
)
STOPS = [1, 2, 4, 8]
BUFFER = np.ctypeslib.ndpointer(dtype=np.float64, flags="C_CONTIGUOUS")


def library(name):
    with tempfile.TemporaryDirectory() as work:
        so = Path(work) / (name + ".so")
        subprocess.run(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-ffp-contract=off",
                "-fno-math-errno",
                "-march=native",
                "-fopenmp",
                "-fPIC",
                "-shared",
                str(ROOT / (name + ".cpp")),
                "-o",
                str(so),
            ],
            check=True,
        )
        return ct.CDLL(str(so))


def sitnikov(steps=512, n=512, jobs=8, grid=GRID, radii=R, shift=0.0, until=8):
    if grid.ndim != 2 or grid.shape[1] != 4 or radii.ndim != 1 or min(steps, n, jobs) < 1:
        raise ValueError("Expected centres with four columns and a vector of radii")
    fn = library("sitnikov").integrate
    fn.argtypes = [ct.c_int] * 3 + [
        ct.c_double,
        ct.c_int,
        BUFFER,
        ct.c_int,
        BUFFER,
        ct.c_int,
        BUFFER,
        BUFFER,
    ]
    fn.restype = None
    assert until in STOPS
    nominal = np.zeros((len(grid), 4, 7))
    cloud = np.zeros((len(grid), len(radii), 4, n, 2))
    fn(steps, n, jobs, shift, until, grid, len(grid), radii, len(radii), nominal, cloud)
    assert np.isfinite(nominal).all() and np.isfinite(cloud).all()
    return nominal[:, :, :2], nominal[:, :, 2:6].reshape(-1, 4, 2, 2), nominal[:, :, 6], cloud


def figure(steps=768, n=512, jobs=8, radii=R, shift=0.0):
    if min(steps, n, jobs) < 1 or steps % 48 or radii.ndim != 1:
        raise ValueError("Use a positive multiple of 48 steps and a vector of radii")
    fn = library("figure").eight
    fn.argtypes = [ct.c_int] * 4 + [BUFFER, ct.c_double, BUFFER, BUFFER, BUFFER]
    fn.restype = ct.c_double
    z = np.empty((24, 3, 6))
    j = np.empty((24, 3, 6, 2))
    c = np.empty((24, len(radii), 3, n, 6))
    minimum = fn(steps, n, jobs, len(radii), radii, shift, z, j, c)
    assert np.isfinite(c).all() and np.isfinite(j).all()
    return z, j, minimum, c


def rates(steps=2048, jobs=8):
    fn = library("sitnikov").rates
    fn.argtypes = [ct.c_int, ct.c_int, BUFFER, ct.c_int, BUFFER]
    fn.restype = None
    q = np.empty((len(GRID), 4, 7))
    fn(steps, jobs, GRID, len(GRID), q)
    s = np.linalg.svd(q[:, :, :4].reshape(-1, 4, 2, 2), compute_uv=False)[..., 0]
    return (q[:, :, 4] + np.log(s)) / np.array([8, 16, 32, 64]), q[:, :, 5], q[:, :, 6]
