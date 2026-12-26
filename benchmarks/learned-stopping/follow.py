"""Counterfactual answer checks, without access to any true unseen colour."""

import json
import sys
from pathlib import Path

import numpy as np

from evaluate import execute, metrics, table
from net import features, forward
from partial import MODES, masked
from protocol import ROOT, load
from world import words


def logits(models, x):
    f = features(x)
    z = np.mean([forward(f, m)[0] for m in models], axis=0)
    z[:, 1:][x != 4] = -np.inf
    return np.column_stack((z[:, 0], -z[:, 0], z[:, 1:]))


def options(models, price):
    # Batched evaluation of all hypothetical histories. This array depends
    # only on parameters and the legal alphabet, never on test data.
    m = words(7, 5)
    raw = np.concatenate([logits(models, m[i : i + 4096]) for i in range(0, len(m), 4096)])
    best = raw.max(axis=1).clip(0, 1)
    now = raw[:, 0:2].max(axis=1).clip(0, 1)
    backup = raw.copy()
    finish = raw.copy()
    for j in range(7):
        ix = np.where(m[:, j] == 4)[0]
        child = ix[:, None] - np.arange(1, 5) * 5**j
        backup[ix, j + 2] = best[child].mean(axis=1) - 2 * price
        finish[ix, j + 2] = np.maximum(raw[ix, j + 2], now[child].mean(axis=1) - 2 * price)
    return {
        k: np.argmax(z, axis=1) for k, z in [("raw", raw), ("backup", backup), ("finish", finish)]
    }


def check(folder, layout, mode):
    task, log, held, price = masked(layout, mode if mode in MODES else "full")
    x = (
        np.vstack([held, log[0]])
        if mode not in ("proper", "three")
        else np.vstack([held, masked(layout, "full")[1][0]])
    )
    y, h = task.truth(x)
    n = len(held)
    if mode in MODES:
        models = [load(folder / f"{mode}-{layout}.npz")]
    else:
        models = [
            load(folder / f"main-{layout}-{i}.npz") for i in range(5 if mode == "ensemble" else 1)
        ]
    votes = options(models, price)
    assert np.array_equal(votes["raw"], table(models))
    result = {}
    for key, action in votes.items():
        g, r = execute(action, x)
        mismatched = r[:n] != h[:n]
        first = np.where(mismatched.any(axis=1), mismatched.argmax(axis=1) + 1, 0)
        result[key] = dict(
            held=metrics(g[:n], r[:n], y[:n], h[:n], price),
            full=metrics(g, r, y, h, price),
            deviations=np.bincount(first, minlength=8).tolist(),
        )
    return dict(mode=mode, layout=layout, readings=int((log[0] != 4).sum()), results=result)


def suite(folder):
    return [
        check(folder, i, k)
        for start, stop, types in ((1100, 1112, ("first", "ensemble")), (2100, 2108, MODES))
        for i in range(start, stop)
        for k in types
    ]


def summary(rows):
    for mode in ("first", "ensemble", *MODES):
        part = [r for r in rows if r["mode"] == mode]
        print(mode, sum(r["readings"] for r in part) / len(part))
        for key in ("raw", "backup", "finish"):
            sample = [r["results"][key]["held"] for r in part]
            a = sum(v["ordered"] for v in sample)
            t = sum(v["total"] for v in sample)
            print(
                key,
                a,
                t,
                round(100 * a / t, 3),
                *[
                    round(np.mean([v[g] for v in sample]), 6)
                    for g in ("success", "readings", "payoff")
                ],
                np.sum([r["results"][key]["deviations"] for r in part], axis=0),
            )


if __name__ == "__main__":
    rows = suite(Path(sys.argv[1]))
    summary(rows)
    (ROOT / "data" / "follow.json").write_text(json.dumps(rows, indent=1, sort_keys=True) + "\n")
