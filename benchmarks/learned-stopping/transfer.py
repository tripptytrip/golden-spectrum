"""Use one head learned on two readings. Fit only the outcome model on new layouts."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from confirm import deeper
from evaluate import execute, metrics, oracle_bounds, plan
from product import output, records, solve
from protocol import ROOT
from world import COMB, build, split


def newtask(layout):
    return deeper(layout) if layout < 4200 or layout >= 5100 else build(7, COMB, layout)


def decide(w, head, x, method="last"):
    # Histories, not unseen answers, index the predictor. Calculate each once.
    m = x.shape[1]
    hidden = np.full_like(x, 4)
    g = np.zeros(len(x), dtype="i1")
    r = np.full_like(x, -1)
    margin = np.inf
    for step in range(m + 1):
        active = np.flatnonzero(g == 0)
        if not len(active):
            break
        mask, inv = np.unique(hidden[active], axis=0, return_inverse=True)
        actions = []
        for start in range(0, len(mask), 128):
            z = mask[start : start + 128]
            mean, last, now = records(z, w)
            v = last if method == "last" else now
            reading = head[1] * v + head[2]
            reading[z != 4] = -np.inf
            logits = np.column_stack((head[0] * mean, -head[0] * mean, reading))
            ordered = np.sort(logits, axis=1)
            margin = min(margin, (ordered[:, -1] - ordered[:, -2]).min())
            actions.append(logits.argmax(axis=1))
        a = np.concatenate(actions)[inv.ravel()]
        g[active[a == 0]] = 1
        g[active[a == 1]] = -1
        press = active[a >= 2]
        ids = a[a >= 2] - 2
        if len(press):
            assert step < m
            r[press, step] = ids
            hidden[press, ids] = x[press, ids]
    assert (g != 0).all()
    return g, r, float(margin)


def experiment(args):
    folder, layout, head, failed, stored = args
    task = newtask(layout)
    log, held = split(task, layout + 10000)
    dest = folder / f"outcome-{layout}.npy"
    if stored is None:
        w, loss = solve(log, layout)
        np.save(dest, w)
    else:
        w = np.load(dest)
        loss = stored[layout]
        x0, g0, c0 = log
        fitted = np.mean((output(x0, w) - g0 * (2 * c0 - 1)) ** 2)
        np.testing.assert_allclose(fitted, min(loss), rtol=1e-10, atol=1e-14)
    x = np.vstack([held, log[0]])
    y, path = task.truth(x)
    bounds = oracle_bounds(path, 0.05)
    n = len(held)
    pred = output(x, w)
    results = {}

    def record(key, g, r):
        res = dict(
            held=metrics(g[:n], r[:n], y[:n], path[:n], 0.05), full=metrics(g, r, y, path, 0.05)
        )
        depths = (path[:n] >= 0).sum(axis=1)
        res["by_length"] = {}
        for d in np.unique(depths):
            idx = np.flatnonzero(depths == d)
            res["by_length"][str(d)] = metrics(g[idx], r[idx], y[idx], path[idx], 0.05)
        results[key] = res

    margins = {}
    for k, p, method in [
        ("trained", head, "last"),
        ("immediate", head, "now"),
        ("full_price", failed, "last"),
    ]:
        g, r, margins[k] = decide(w, p, x, method)
        record(k, g, r)
    fixed, _ = plan(log[0], log[1] * (2 * log[2] - 1), 0.05)
    record("empirical", *execute(fixed, x))
    return dict(
        layout=layout,
        loss=loss,
        held_errors=int((np.sign(pred[:n]) != y[:n]).sum()),
        max_deviation=float(abs(pred - y).max()),
        margins=margins,
        bounds=bounds,
        results=results,
    )


def suite(folder, jobs, heads, stored=None):
    assert heads[1]["seed"] == 61 and heads[1]["ramp"] and not heads[0]["ramp"]
    args = [
        (folder, i, heads[1]["weights"], heads[0]["weights"], stored)
        for i in [*range(4100, 4112), *range(4200, 4208)]
    ]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        return list(pool.map(experiment, args))


def describe(out):
    for x in out:
        r = x["results"]["trained"]["held"]
        print(
            x["layout"],
            x["held_errors"],
            r["ordered"],
            r["success"],
            r["readings"],
            x["margins"]["trained"],
        )
    for deep in (True, False):
        for name in ("trained", "immediate", "full_price", "empirical"):
            v = [r["results"][name]["held"] for r in out if (r["layout"] < 4200) == deep]
            print(
                deep,
                name,
                *[sum(x[k] for x in v) for k in ("total", "ordered", "exact_and_correct")],
                *[round(np.mean([x[k] for x in v]), 6) for k in ("success", "readings", "payoff")],
            )


if __name__ == "__main__":
    out = suite(
        Path(sys.argv[1]), int(sys.argv[2]), json.loads((ROOT / "data" / "cost.json").read_text())
    )
    describe(out)
    (ROOT / "data" / "transfer.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
