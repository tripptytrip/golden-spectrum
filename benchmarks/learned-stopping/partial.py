"""Matched follow-up with independent, missing practice readings."""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from fit import train
from protocol import configure

MODES = ("full", "proper", "three")


def masked(layout, mode):
    task, (x, g, win), held, price = configure("main", layout)
    rng = np.random.default_rng(30000 + layout)
    if mode == "full":
        seen = np.ones(x.shape, dtype=bool)
    elif mode == "proper":
        seen = rng.random(x.shape) < 0.8
        while True:
            reject = seen.all(axis=1) | ~seen.any(axis=1)
            if not reject.any():
                break
            seen[reject] = rng.random((int(reject.sum()), 7)) < 0.8
    elif mode == "three":
        seen = rng.permuted(np.tile(np.arange(7), (len(x), 1)), axis=1) < 3
    else:
        raise ValueError(mode)
    if mode != "full":
        assert not seen.all(axis=1).any()
    return task, (np.where(seen, x, 4), g, win), held, price


def fit_one(args):
    folder, layout, mode = args
    _, log, _, _ = masked(layout, mode)
    params = train(log, 100000 + 10 * layout)
    np.savez(folder / f"{mode}-{layout}.npz", *params)
    return layout, mode


def launch(folder, jobs):
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for result in pool.map(fit_one, [(folder, i, m) for i in range(2100, 2108) for m in MODES]):
            print(result, flush=True)


if __name__ == "__main__":
    launch(Path(sys.argv[1]), int(sys.argv[2]))
