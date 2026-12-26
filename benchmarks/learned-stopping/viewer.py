"""Build the entirely local demonstration from the fitted coefficients."""

import argparse
import json

import numpy as np

from protocol import ROOT
from transfer import newtask
from world import split


def evidence():
    folder = ROOT / "data"
    task = newtask(4100)
    _, x = split(task, 14100)
    ids = [1, 8, 0, 9]
    _, h = task.truth(x[ids])
    assert list((h >= 0).sum(axis=1)) == [2, 3, 4, 5]
    with np.load(folder / "outcomes.npz") as fits:
        weights = fits["outcome-4100"].tolist()
    head = json.loads((folder / "cost.json").read_text())[1]["weights"]
    gaps = json.loads((folder / "gaps.json").read_text())
    scores = {}
    for k in (5, 6, 7):
        scores[k] = []
        for method in ("24", "8", "direct"):
            rows = [z["results"][method]["held"] for z in gaps if z["visible"] == k]
            scores[k].append(
                dict(
                    accuracy=float(np.mean([z["success"] for z in rows])),
                    ordered=sum(z["exact_and_correct"] for z in rows),
                    average=float(np.mean([z["readings"] for z in rows])),
                )
            )
    return dict(
        head=head,
        w=weights,
        examples=x[ids].tolist(),
        ids=ids,
        table=scores,
        check=dict(start=task.start, child=task.children.tolist(), code=task.code.tolist()),
    )


def html():
    data = json.dumps(evidence(), separators=(",", ":"), allow_nan=False)
    return (ROOT / "viewer.html.in").read_text().replace("@@FITTED@@", data)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.check:
        assert (ROOT / "explore.html").read_text() == html()
        print("Viewer matches the published models and scores.")
    else:
        (ROOT / "explore.html").write_text(html())
