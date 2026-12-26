"""Enumerate tests for a deterministic policy. The full-data oracle is evaluation only."""

import json
from collections import Counter
from pathlib import Path

import numpy as np

from net import features, forward, run
from protocol import ROOT, configure, load, specs
from world import words


def table(params):
    """One row per possible partial history. Unavailable readings never win."""
    history = words(7, 5)
    rows = []
    for start in range(0, len(history), 4096):
        obs = history[start : start + 4096]
        pred = np.mean([forward(features(obs), w)[0] for w in params], axis=0)
        pred[:, 1:][obs != 4] = -np.inf
        rows.append(np.argmax(np.column_stack((pred[:, 0], -pred[:, 0], pred[:, 1:])), axis=1))
    return np.concatenate(rows).astype("i1")


def execute(actions, x):
    n = x.shape[1]
    path = np.full_like(x, -1)
    guess = np.zeros(len(x), dtype="i1")
    positions = np.full(len(x), 5**n - 1, dtype=int)
    who = np.arange(len(x))
    for k in range(n + 1):
        if not len(who):
            break
        code = actions[positions[who]]
        guess[who[code == 0]] = 1
        guess[who[code == 1]] = -1
        who = who[code >= 2]
        if not len(who):
            break
        j = code[code >= 2].astype(int) - 2
        assert np.all(positions[who] // 5**j % 5 == 4)
        path[who, k] = j
        positions[who] -= (4 - x[who, j]) * 5**j
    assert abs(guess).min() == 1
    return guess, path


def plan(x, y, price):
    """Backward induction for the empirical distribution, using exact integers.

    Store 20 times the total improvement over blind guessing. The best stop
    value in these units is 10 times the absolute sum of labels.
    """
    n = x.shape[1]
    p = 5 ** np.arange(n)
    m = 5**n
    action = np.zeros(m, dtype=np.int8)
    idx = x @ p
    base_count = np.bincount(idx, minlength=m)
    base_label = np.bincount(idx, weights=y, minlength=m).astype(int)
    count = base_count.copy()
    signed = base_label.copy()
    value = np.zeros(m, dtype=np.int64)
    mask = words(n, 5)
    unread = (mask == 4).sum(axis=1)
    for depth in range(n + 1):
        ids = np.where(unread == depth)[0]
        if depth:
            j = (mask[ids] == 4).argmax(axis=1)
            kids = ids[:, None] - p[j, None] * np.arange(1, 5)
            count[ids] = count[kids].sum(axis=1)
            signed[ids] = signed[kids].sum(axis=1)
        value[ids] = 10 * abs(signed[ids])
        action[ids] = signed[ids] < 0
        for j in range(n):
            z = ids[mask[ids, j] == 4]
            opt = sum(value[z - k * p[j]] for k in range(1, 5)) - int(round(20 * price)) * count[z]
            improved = opt > value[z]
            action[z[improved]] = j + 2
            value[z[improved]] = opt[improved]
    assert count[-1] == len(y)
    return action, float(0.5 + value[-1] / (20 * len(y)))


def oracle_bounds(path, price):
    n = path.shape[1]
    keys = np.where(path >= 0, 1 << np.maximum(path.astype(int), 0), 0).sum(axis=1)
    coverage = np.bincount(keys, minlength=1 << n)
    for i in range(n):
        for j in range(1 << n):
            if j & (1 << i):
                coverage[j] += coverage[j ^ (1 << i)]
    fixed = [
        0.5 + 0.5 * count / len(path) - price * mask.bit_count()
        for mask, count in enumerate(coverage)
    ]
    d = (path >= 0).sum(axis=1)
    length = [0.5 + 0.5 * (d <= k).mean() - price * k for k in range(n + 1)]
    return dict(
        fixed=float(max(fixed)),
        constant_length=float(max(length)),
        best_length=int(np.argmax(length)),
        route_net=float(1 - price * d.mean()),
        lengths={str(i): int(c) for i, c in Counter(d).items()},
    )


def metrics(guess, route, true, path, price):
    t = (route >= 0).sum(axis=1)
    correct = np.full(len(t), 0.5) if true is None else (guess == true)
    score = dict(
        total=len(t),
        success=float(correct.mean()),
        readings=float(t.mean()),
        payoff=float(correct.mean() - price * t.mean()),
        stops=int((t == 0).sum()),
    )
    if true is not None:
        d = (path >= 0).sum(axis=1)
        same = (path == route).all(axis=1)
        covered = (np.sort(path, axis=1) == np.sort(route, axis=1)).all(axis=1)
        score.update(
            ordered=int(same.sum()),
            exact_set=int(covered.sum()),
            exact_and_correct=int((same & correct).sum()),
            right_length=int((d == t).sum()),
            first=int((path[:, 0] == route[:, 0]).sum()),
            short=int((t < d).sum()),
            long=int((t > d).sum()),
        )
    return score


def examine(name, layout, folder):
    task, log, held, price = configure(name, layout)
    x = np.vstack([held, log[0]])
    y, path = task.truth(x)
    stop = len(held)
    if name == "null":
        y = None
        bounds = dict(fixed=0.5, constant_length=0.5, optimal=0.5)
    else:
        bounds = oracle_bounds(path, price)
        op, pay = plan(x, y, price)
        bounds["optimal"] = pay
        if price == 0.05:
            assert pay == bounds["route_net"] or abs(pay - bounds["route_net"]) < 1e-14
    results = {}

    def record(key, actions):
        g, r = execute(actions, x)
        row = dict(
            full=metrics(g, r, y, path, price),
            held=metrics(
                g[:stop], r[:stop], y[:stop] if y is not None else None, path[:stop], price
            ),
        )
        assert row["full"]["payoff"] <= bounds["optimal"] + 1e-14
        if name == "main":
            d = (path[:stop] >= 0).sum(axis=1)
            row["depth"] = {}
            for k in (2, 3, 4):
                keep = np.where(d == k)[0]
                row["depth"][str(k)] = metrics(g[keep], r[keep], y[keep], path[keep], price)
        results[key] = row
        return g, r

    bank = [
        load(folder / f"{name}-{layout}-{index}.npz") for index in range(5 if name == "main" else 1)
    ]
    for k, model in enumerate(bank):
        g, r = record(str(k), table([model]))
        if k == 0:
            a, b = run(model, held)
            assert np.array_equal(a, g[:stop]) and np.array_equal(b, r[:stop])
    if name == "main":
        record("ensemble", table(bank))
    empirical, _ = plan(log[0], log[1] * (2 * log[2] - 1), price)
    record("empirical", empirical)
    if name != "null":
        record("oracle", op)
        assert abs(results["oracle"]["full"]["payoff"] - bounds["optimal"]) < 1e-14
    return dict(name=name, layout=layout, price=price, bounds=bounds, results=results)


def study(folder):
    rows = []
    for name, layout in specs():
        r = examine(name, layout, folder)
        rows.append(r)
        p = r["results"]["0"]["held"]
        e = r["results"].get("ensemble", {}).get("held", {})
        print(
            name,
            layout,
            "acc %.4f length %.4f net %.4f best %.4f"
            % (p["success"], p["readings"], p["payoff"], r["bounds"]["optimal"]),
            "route",
            p.get("ordered"),
            e.get("ordered"),
            flush=True,
        )
    return rows


if __name__ == "__main__":
    import sys

    (ROOT / "data" / "results.json").write_text(
        json.dumps(study(Path(sys.argv[1])), indent=1, sort_keys=True) + "\n"
    )
