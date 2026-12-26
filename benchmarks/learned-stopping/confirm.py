"""Follow-up on unrevealed layouts, including a five-reading stress test."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from evaluate import execute, metrics, oracle_bounds, plan
from fit import train
from follow import options
from protocol import ROOT, load
from world import COMB, Task, build, split


def deeper(layout):
    # Gate chain: stop on L0, L1, L2; the last gate picks L0 or L1.
    # Nodes can be shared by disjoint branches. None repeats along a route.
    rng = np.random.default_rng(layout)
    perm = rng.permutation(7)
    ch = np.full((7, 2), -1, dtype="i2")
    ch[perm[:4]] = perm[np.array([[4, 1], [5, 2], [6, 3], [4, 5]])]
    code = rng.permuted(np.tile(np.arange(4, dtype="i1"), (7, 1)), axis=1)
    return Task(ch, code, int(perm[0]))


def variants():
    for i in range(3100, 3112):
        yield i, 7
        if i <= 3103:
            for k in (4, 5, 6):
                yield i, k
    for i in range(3200, 3204):
        yield i, 7


def setting(layout, k):
    task = deeper(layout) if layout >= 3200 else build(7, COMB, layout)
    log, held = split(task, layout + 10000)
    x, g, win = log
    perm = np.random.default_rng(30000 + layout).permuted(
        np.tile(np.arange(7), (len(x), 1)), axis=1
    )
    return task, (np.where(perm < k, x, 4), g, win), held, x


def job(desc):
    folder, i, k, index = desc
    _, log, _, _ = setting(i, k)
    p = train(log, 100000 + 10 * i + index)
    np.savez(folder / f"check-{i}-{k}-{index}.npz", *p)
    return i, k, index


def launch(folder, jobs):
    q = [(folder, i, k, j) for i, k in variants() for j in range(5 if k == 7 else 1)]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for z, r in enumerate(pool.map(job, q)):
            if (z + 1) % 8 == 0:
                print(z + 1, len(q), r, flush=True)


def report(folder, i, k):
    task, log, held, train_x = setting(i, k)
    x = np.vstack([held, train_x])
    y, h = task.truth(x)
    bounds = oracle_bounds(h, 0.05)
    _, pay = plan(x, y, 0.05)
    assert abs(bounds["route_net"] - pay) < 1e-12
    bounds["optimal"] = pay
    models = [load(folder / f"check-{i}-{k}-{ix}.npz") for ix in range(5 if k == 7 else 1)]
    policies = {}
    for count in sorted({1, len(models)}):
        for method, act in options(models[:count], 0.05).items():
            if method == "backup":
                continue
            g, r = execute(act, x)
            res = {}
            for tag, ids in [("full", np.arange(len(x))), ("held", np.arange(len(held)))]:
                res[tag] = metrics(g[ids], r[ids], y[ids], h[ids], 0.05)
            assert res["full"]["payoff"] <= pay + 1e-11
            dep = (h[: len(held)] >= 0).sum(axis=1)
            res["depth"] = {}
            for d in np.unique(dep):
                take = np.flatnonzero(dep == d)
                res["depth"][str(d)] = metrics(g[take], r[take], y[take], h[take], 0.05)
            policies[f"{count}-{method}"] = res
    return dict(layout=i, width=k, bounds=bounds, policies=policies)


def suite(folder):
    return [report(folder, i, k) for i, k in variants()]


def describe(rows):
    for tag, deep, k in [
        ("main", False, 7),
        ("four", False, 4),
        ("five", False, 5),
        ("six", False, 6),
        ("deep", True, 7),
    ]:
        group = [r for r in rows if (r["layout"] >= 3200) == deep and r["width"] == k]
        for policy in group[0]["policies"]:
            data = [r["policies"][policy]["held"] for r in group]
            print(
                tag,
                policy,
                *[
                    sum(v[m] for v in data)
                    for m in ("total", "ordered", "exact_and_correct", "short", "long")
                ],
                *[
                    round(np.mean([v[m] for v in data]), 6)
                    for m in ("readings", "success", "payoff")
                ],
                flush=True,
            )


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    launch(folder, int(sys.argv[2]))
    results = suite(folder)
    describe(results)
    (ROOT / "data" / "confirm.json").write_text(
        json.dumps(results, indent=1, sort_keys=True) + "\n"
    )
