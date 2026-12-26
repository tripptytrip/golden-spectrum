"""Read shuffled pairs or raw binary measurements. No access to the evaluator."""

import argparse
import ctypes as ct
import json
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from train import ROOT, truth


def trained(revised=True):
    name = "revised" if revised else "networks"
    rows = json.loads((ROOT / "data" / (name + ".json")).read_text())
    return truth(next(row for row in rows if row["seed"] == (2601 if revised else 1601)))


class Reader:
    def __init__(self):
        with tempfile.TemporaryDirectory() as directory:
            so = Path(directory) / "read.so"
            subprocess.run(
                [
                    "g++",
                    "-O3",
                    "-std=c++17",
                    "-ffp-contract=off",
                    "-march=native",
                    "-fPIC",
                    "-shared",
                    str(ROOT / "discover.cpp"),
                    "-o",
                    str(so),
                ],
                check=True,
            )
            self.fn = ct.CDLL(str(so)).discover

        def array(dtype):
            return np.ctypeslib.ndpointer(dtype=dtype, flags="C_CONTIGUOUS")

        self.fn.argtypes = [
            ct.c_int,
            array(np.float64),
            array(np.uint64),
            ct.c_int,
            ct.c_int,
            ct.c_int,
            array(np.uint64),
            array(np.int32),
        ]
        self.fn.restype = ct.c_int

    def read(self, table, *, points=None, bits=None):
        assert len(table) == 4 and set(table) <= {0, 1}
        code = sum(int(v) << i for i, v in enumerate(table))
        assert (points is None) != (bits is None)
        if bits is not None:
            assert bits.ndim == 2 and len(bits) and np.all((bits == 0) | (bits == 1))
            n = bits.shape[1]
            raw = np.packbits(
                np.pad(bits.astype(np.uint8), ((0, 0), (0, -n % 64))), axis=1, bitorder="little"
            )
            seed = raw.view(np.uint64)
            coords = np.empty(0)
        else:
            n = len(points)
            assert points.shape == (n, 2) and np.isfinite(points).all()
            coords = np.ascontiguousarray(points, dtype=float)
            seed = np.empty(0, dtype=np.uint64)
        assert n % 2 == 0 and n >= 4
        capacity = 2 * n
        while True:
            matrix = np.empty((capacity, (n + 63) // 64), dtype=np.uint64)
            indices = np.empty(capacity, dtype=np.int32)
            m = self.fn(n, coords, seed, len(seed), code, capacity, matrix, indices)
            if m >= 0:
                break
            capacity = max(-m, capacity * 2)
        return matrix[:m].copy(), indices[:m].copy()


def expand(matrix, n):
    return np.unpackbits(matrix.view(np.uint8), axis=1, bitorder="little")[:, :n]


def batch(source, dest, jobs):
    # source has shape cases x observations x 2. Persist all decisions before scoring.
    x = np.load(source, mmap_mode="r")
    read = Reader().read
    revised = trained()

    def attempt(cloud):
        return read(revised, points=cloud)

    with ThreadPoolExecutor(jobs) as pool:
        output = list(pool.map(attempt, x))
    cuts = [o[0] for o in output]
    offset = np.cumsum([0] + [len(k) for k in cuts])
    stages = [o[1] for o in output]
    np.savez(dest, cuts=np.concatenate(cuts), offset=offset, stage=np.concatenate(stages))
    print(len(x), "views read.", sum(len(k) == 0 for k in cuts), "degenerate views.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--jobs", type=int, default=8)
    a = p.parse_args()
    batch(a.source, a.dest, a.jobs)
