"""The frozen study design. Fit workers receive no evaluator or path annotations."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from fit import train
from world import BALANCED, COMB, SHORT, SMALL, build, split

ROOT = Path(__file__).resolve().parent
SHAPES = {
    "main": COMB,
    "single": None,
    "short": SHORT,
    "mixed": SMALL,
    "balanced": BALANCED,
    "null": COMB,
    "scarce": COMB,
    "price": COMB,
}


def specs():
    for name in SHAPES:
        first = 1100 + 100 * list(SHAPES).index(name) if name not in ("scarce", "price") else 1100
        for layout in range(first, first + (12 if name == "main" else 4)):
            yield name, layout


def configure(name, layout):
    task = build(7, SHAPES[name], layout)
    log, held = split(task, layout + 10000, 0.125 if name == "scarce" else 0.5)
    if name == "null":
        rng = np.random.default_rng(layout + 20000)
        # Independent fair labels drawn once on every calibration word.
        # On fresh objects the answer remains an independent fair bit.
        x, guess, credit = log
        credit = rng.integers(0, 2, size=len(guess), dtype=np.int8)
        log = x, guess, credit
    return task, log, held, 0.20 if name == "price" else 0.05


def job(args):
    name, layout, index, folder = args
    _, log, _, price = configure(name, layout)
    params = train(log, 100000 + 10 * layout + index, price=2 * price)
    np.savez(folder / f"{name}-{layout}-{index}.npz", *params)
    return (name, layout, index)


def load(path):
    with np.load(path) as arrays:
        return [arrays[k] for k in arrays.files]


def launch(folder, jobs):
    folder.mkdir(parents=True, exist_ok=True)
    queue = [
        (name, layout, k, folder)
        for name, layout in specs()
        for k in range(5 if name == "main" else 1)
    ]
    with ProcessPoolExecutor(max_workers=jobs) as workers:
        for j, desc in enumerate(workers.map(job, queue)):
            if (j + 1) % 4 == 0:
                print(f"{j + 1} / {len(queue)} policies", desc, flush=True)


if __name__ == "__main__":
    import sys

    launch(Path(sys.argv[1]), int(sys.argv[2]))
