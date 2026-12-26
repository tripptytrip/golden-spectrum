"""Physical renderer and anonymiser. Only the shuffled views go to the learner."""

import argparse
import ctypes as ct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "three-body-directions"))
import simulate


def early(steps, n, jobs):
    assert steps % 8 == 0
    g, r = simulate.GRID, simulate.R
    with tempfile.TemporaryDirectory() as work:
        lib = Path(work) / "early.so"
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
                str(ROOT / "early.cpp"),
                "-o",
                str(lib),
            ],
            check=True,
        )
        f = ct.CDLL(str(lib)).short_run
    b = simulate.BUFFER
    f.argtypes = [ct.c_int, ct.c_int, ct.c_int, b, ct.c_int, b, ct.c_int, b]
    f.restype = None
    y = np.empty((len(g), len(r), n, 2))
    f(steps, n, jobs, g, len(g), r, len(r), y)
    return y.reshape(-1, n, 2)


def make(directory, jobs, coarse=False):
    n = 512
    rng = np.random.default_rng(437590)
    steps = 2048 if coarse else 4096
    x = early(steps, n, jobs)
    if not coarse:
        err = abs(x - early(2048, n, jobs)).max()
        assert err < 1e-9
        print("Early refinement", err, flush=True)
    y = simulate.sitnikov(steps, n, jobs)[3].reshape(len(x), 4, n, 2)
    f = simulate.figure(768 if coarse else 1536, n, jobs)[3].reshape(-1, n, 3, 2)
    z = (2 * f[:, :, 2] - f[:, :, 0] - f[:, :, 1]) / np.sqrt(6.0)
    # Keep the original early-to-later matches for prediction in the answer file.
    raw = np.concatenate([x, y.reshape(-1, n, 2), z, x.copy()])
    for frame in raw[-len(x) :]:
        rng.shuffle(frame[:, 1])
    anonymise(directory, raw, rng, [len(x), len(y) * 4, len(z), len(x)], matched=y)


def fresh(directory, jobs):
    rng = np.random.default_rng(26001226)
    grid = np.column_stack(
        [rng.uniform(a, b, 128) for a, b in [(0, 0.35), (0, 2 * np.pi), (-0.25, 0.25), (0.45, 1.6)]]
    )
    y = simulate.sitnikov(4096, 512, jobs, grid=grid)[3].reshape(-1, 512, 2)
    anonymise(directory, y, rng, [len(y)], grid=grid)


def anonymise(directory, raw, rng, counts, **extra):
    cases, n, _ = raw.shape
    keys = rng.permuted(np.tile(np.arange(n), (cases, 1)), axis=1)
    location = rng.permutation(cases)
    data = np.take_along_axis(raw, keys[..., None], axis=1)
    # Nuisance changes of coordinates include channel swaps, sign conventions,
    # independent changes of scale and translation. No system descriptor goes in.
    data *= rng.choice([-1.0, 1.0], size=(cases, 1, 2)) * rng.uniform(0.75, 1.25, (cases, 1, 2))
    data += rng.uniform(-1, 1, size=(cases, 1, 2))
    exchange = rng.random(cases) < 0.5
    data[exchange] = data[exchange, :, ::-1]
    np.save(directory / "views.npy", data[location])
    np.savez(
        directory / "answer.npz",
        **extra,
        keys=keys,
        location=location,
        counts=counts,
    )
    print("Anonymous views", data.shape, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument("--coarse", action="store_true")
    p.add_argument("--fresh", action="store_true")
    a = p.parse_args()
    a.directory.mkdir(exist_ok=True, parents=True)
    if a.fresh:
        fresh(a.directory, a.jobs)
    else:
        make(a.directory, a.jobs, a.coarse)
