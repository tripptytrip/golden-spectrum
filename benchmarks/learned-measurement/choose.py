"""Freeze proposed actions before drawing any new outcomes."""

import csv
import hashlib
import json

import numpy as np

from net import coordinates, pick, probs, read_weights
from world import DATA, ROOT, old_records, train_grid

MENUS = {
    "interior": (np.arange(162, 195, 2), np.arange(65, 128)),
    "larger": (np.arange(330, 451, 2), np.arange(131, 258)),
    "gap": (np.arange(164, 193, 4), np.arange(33, 81)),
    "switch": (np.arange(162, 193, 6), np.arange(50, 104)),
}


def check(name="frozen.sha256"):
    for line in (ROOT / name).read_text().splitlines():
        sha, path = line.split()
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == sha, path


def model(name):
    obj = json.loads((DATA / "model.json").read_text())[name]
    weights = [read_weights(e) for e in obj["fits"]]
    return weights, obj["selected"]


def line_fit():
    x, t = train_grid()
    _, fraction = old_records(231226850, 4096)
    winners = x[pick(fraction.reshape(len(t), len(x)) - 0.5)]
    return np.linalg.lstsq(np.column_stack([t, np.ones(len(t))]), winners, rcond=None)[0]


def record():
    check()
    weights, primary = model("coordinates")
    a, b = line_fit()
    print("Training winners fitted by", a, b)
    rng = np.random.default_rng(231226860)
    x0, t0 = train_grid()
    assert 88 not in x0 and 176 not in t0
    rows = []
    for label, (targets, options) in MENUS.items():
        assert not set(targets) & set(t0)
        for t in targets:
            x = rng.permutation(options)
            features = np.column_stack([x, np.full(len(x), t)])
            z = np.stack([coordinates(w, features) for w in weights])
            chosen = pick(z)
            i = chosen[primary]
            second = np.argsort(abs(z[primary]))[-2]
            line = x[abs(x - a * t - b).argmin()]
            near = x[abs(x - t).argmin()]
            rows.append(
                [
                    label,
                    t,
                    len(x),
                    x[i],
                    int(z[primary, i] >= 0),
                    probs(z[primary, i]),
                    x[second],
                    line,
                    near,
                    *x[chosen],
                ]
            )
    dest = DATA / "choices.csv"
    with dest.open("w") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            [
                "menu",
                "t",
                "count",
                "size",
                "same",
                "estimate",
                "runner_up",
                "line",
                "nearest",
                "s0",
                "s1",
                "s2",
            ]
        )
        out.writerows(rows)
    sha = hashlib.sha256(dest.read_bytes()).hexdigest()
    (DATA / "choices.sha256").write_text(f"{sha}  data/choices.csv\n")


if __name__ == "__main__":
    record()
