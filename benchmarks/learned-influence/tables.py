"""Freeze inputs for both the predictor and the scorer. No influence calculation."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from game import ROOT

PREVIOUS = ROOT.parent / "learned-stopping"
sys.path.insert(0, str(PREVIOUS))
from product import output, solve
from transfer import newtask
from world import split, words

OLD = [*range(4100, 4112), *range(4200, 4208)]
NEW = list(range(6100, 6112))
head = json.loads((PREVIOUS / "data/cost.json").read_text())[1]["weights"]


def fit(layout):
    log, _ = split(newtask(layout), layout + 10000)
    return solve(log, layout)


def refit(jobs):
    with ProcessPoolExecutor(jobs) as pool:
        fits = list(pool.map(fit, NEW))
    return {str(i): dict(w=w.tolist(), loss=a) for i, (w, a) in zip(NEW, fits, strict=True)}


def inputs(layout, new):
    task = newtask(layout)
    log, held = split(task, layout + 10000)
    if layout in NEW:
        w = np.array(new[str(layout)]["w"])
    else:
        with np.load(PREVIOUS / "data/outcomes.npz") as f:
            w = f["outcome-" + str(layout)]
    x = words(7)
    val = output(x, w)
    # Index arrays in the tables by button number. Preserve the previous study's
    # least significant first encoding of complete vectors.
    cube = val.reshape((4,) * 7, order="F")
    y, path = task.truth(x)
    ix = held @ 4 ** np.arange(7)
    seen = log[0] @ 4 ** np.arange(7)
    assert len(set(ix) | set(seen)) == len(x)
    return x, cube, ix, y, path


if __name__ == "__main__":
    new = refit(8)
    (ROOT / "data" / "predictors.json").write_text(json.dumps(new, indent=1) + "\n")
    for layout in OLD + NEW:
        x, cube, ix, y, path = inputs(layout, new)
        bad = np.sign(cube.ravel(order="F")) != y
        print(layout, bad.sum(), bad[ix].sum())
