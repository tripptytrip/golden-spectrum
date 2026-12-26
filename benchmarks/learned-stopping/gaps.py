"""Blind spots at calibration. Integrate missing colours in the outcome model."""

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from evaluate import execute, metrics, plan
from fit import replay
from product import Adam, loss_grad, output
from protocol import ROOT
from transfer import decide, newtask
from world import split


def augment(w):
    return np.concatenate([w, w.mean(axis=1, keepdims=True)], axis=1)


def gradient(x, y, w):
    # The gradient of a missing factor is shared equally by its four rows.
    _, d = loss_grad(x, y, augment(w))
    return d[:, :4] + d[:, 4:5] / 4


def masked_fit(x, y, seed, width, steps=1200):
    rng = np.random.default_rng(seed)
    w = 0.7 * rng.normal(size=(x.shape[1], 4, width))
    optim = Adam([w])
    for i in range(steps):
        ix = rng.integers(len(y), size=128)
        g = gradient(x[ix], y[ix], w)
        optim.step([g], 0.02 * (0.02 + 0.98 * (1 - i / steps)))
    return w


def partial_plan(log):
    p, c, ids, mask, legal, mean, pools, available = replay(log)
    v = np.zeros(len(c))
    a = np.zeros(len(c), dtype="i1")
    for rows in pools:
        here = ids[rows]
        # Reconstruct the integer sum of signs from the count and conditional mean.
        total = np.rint(c[here] * mean[rows])
        v[here] = 10 * abs(total) / c[here]
        a[here] = total < 0
        for j in range(7):
            valid = rows[legal[rows, j]]
            h = ids[valid]
            children = h[:, None] - np.arange(1, 5) * p[j]
            new = (v[children] * c[children]).sum(axis=1) / available[valid, j] - 1
            use = new > v[h] + 1e-10
            v[h[use]] = new[use]
            a[h[use]] = j + 2
    return a


def experiment(args):
    layout, k, head = args
    task = newtask(layout)
    (complete, g, c), held = split(task, layout + 10000)
    order = np.random.default_rng(layout + 30000).permuted(
        np.tile(np.arange(7), (len(g), 1)), axis=1
    )
    x = np.where(order < k, complete, 4)
    assert np.all((x < 4).sum(axis=1) == k)
    train = g * (2 * c - 1)
    outputs = {}
    for width in (8, 24):
        ws = [masked_fit(x, train, layout * 100 + i, width) for i in range(3)]
        errors = [float(np.mean((output(x, augment(w)) - train) ** 2)) for w in ws]
        w = ws[int(np.argmin(errors))]
        guess, path, _ = decide(w, head, held)
        outputs[str(width)] = (guess, path, errors)
    a = partial_plan((x, g, c))
    if k == 7:
        base, _ = plan(x, train, 0.05)
        assert np.array_equal(a, base)
    outputs["direct"] = (*execute(a, held), [])
    true, route = task.truth(held)
    lengths = (route >= 0).sum(axis=1)
    results = {}
    for key, (guess, path, errors) in outputs.items():

        def score(t):
            return metrics(guess[t], path[t], true[t], route[t], 0.05)

        results[key] = dict(
            losses=errors,
            held=score(slice(None)),
            depth={str(d): score(lengths == d) for d in range(2, 6)},
        )
    return dict(layout=layout, visible=k, results=results)


def suite(jobs, heads):
    assert heads[1]["ramp"] and heads[1]["seed"] == 61
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        return list(
            pool.map(
                experiment,
                [(i, k, heads[1]["weights"]) for i in range(5100, 5112) for k in (5, 6, 7)],
            )
        )


def describe(data):
    for k in (5, 6, 7):
        for key in ("8", "24", "direct"):
            rows = [r["results"][key]["held"] for r in data if r["visible"] == k]
            print(
                k,
                key,
                sum(v["exact_and_correct"] for v in rows),
                sum(v["total"] for v in rows),
                *[
                    round(np.mean([v[x] for v in rows]), 6)
                    for x in ("success", "readings", "payoff")
                ],
            )


if __name__ == "__main__":
    out = suite(8, json.loads((ROOT / "data" / "cost.json").read_text()))
    describe(out)
    (ROOT / "data" / "gaps.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
