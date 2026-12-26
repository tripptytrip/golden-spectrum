"""Evaluate frozen scorers with the previous three decision coefficients."""

import json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from game import ROOT
from score import bids, groups, params, read
from tables import NEW, OLD, head, inputs


def reference(x, path):
    # Keys use 4 as blank. Build the reference solely for evaluation.
    by_depth = defaultdict(list)
    z = np.full_like(x, 4, dtype=int)
    d = (path >= 0).sum(axis=1)
    for t in range(int(d.max()) + 1):
        ix = np.flatnonzero(d >= t)
        powers = 5 ** np.arange(7)
        who, first, count = np.unique(z[ix] @ powers, return_index=True, return_counts=True)
        assert np.all(count == 4 ** (7 - t))
        code = np.searchsorted(who, z[ix] @ powers)
        freq = np.zeros((len(who), 7))
        for j in range(7):
            active = np.any(path[ix, t:] == j, axis=1)
            freq[:, j] = np.bincount(code[active], minlength=len(who)) / count
        for k, row in enumerate(ix[first]):
            by_depth[t].append((tuple(z[row]), int(path[row, t]), freq[k]))
        press = np.flatnonzero(d > t)
        z[press, path[press, t]] = x[press, path[press, t]]
    return by_depth


def restrict(z, table):
    return table[tuple(slice(None) if a == 4 else a for a in z)]


def decisions(prices, tables):
    g, a, b = head
    m = tables.reshape(len(tables), -1).mean(axis=1) * 2 - 1
    values = np.column_stack((g * m, -g * m, a * prices + b))
    return values.argmax(axis=1) - 2


def item_actions(methods, by_depth, table, first):
    # Batch all reference prefixes. The network sees only the restricted
    # outcome tables and the hypothetical purchase flags. Score every button.
    result = defaultdict(dict)
    for t, rows in by_depth.items():
        z = [r[0] for r in rows]
        cases = np.stack([restrict(h, table) for h in z])
        unread = np.array([[j for j, b in enumerate(h) if b == 4] for h in z])
        true = np.array([r[2][i] for r, i in zip(rows, unread, strict=True)])
        for mode, tag, fits in methods:
            batch = [bids(w, mode, cases) for w in fits]
            for key, v in [
                *[(str(j + first), u) for j, u in enumerate(batch)],
                ("mean", np.mean(batch, axis=0)),
            ]:
                a = decisions(v, cases)
                for i, h in enumerate(z):
                    choice = int(unread[i, a[i]]) if a[i] >= 0 else int(a[i])
                    result[f"{tag}-{mode}-{key}"][h] = (choice, v[i], true[i], rows[i][1])
    return result


def execute(actions, table, mode, fits):
    # Walk the actual policy tree. Re-evaluate off-route states with the
    # same model as on-route states, never defaulting to the reference move.
    guesses = np.zeros(table.shape, dtype="i1")
    requests = np.full(table.shape + (7,), -1, dtype="i1")
    stack = [((4,) * 7, ())]
    while stack:
        z, history = stack.pop()
        if z in actions:
            a = actions[z][0]
        else:
            cube = np.asarray(restrict(z, table))[None]
            free = [j for j, c in enumerate(z) if c == 4]
            v = np.mean([bids(w, mode, cube) for w in fits], axis=0) if free else np.empty((1, 0))
            a = int(decisions(v, cube)[0])
            if a >= 0:
                a = free[a]
        if a < 0:
            idx = tuple(slice(None) if c == 4 else c for c in z)
            guesses[idx] = 1 if a == -2 else -1
            requests[idx + (slice(len(history)),)] = history
        else:
            assert z[a] == 4
            for code in range(4):
                stack.append((z[:a] + (code,) + z[a + 1 :], history + (a,)))
    assert np.all(guesses != 0)
    return guesses.ravel(order="F"), requests.reshape(-1, 7, order="F")


def metrics(actions, y, path, idx, table, mode, fits):
    err = np.concatenate([abs(v - e) for a, v, e, j in actions.values()])
    length = np.array([abs(v.sum() - e.sum()) for a, v, e, j in actions.values()])
    go = sum(j >= 0 and j != a for a, v, e, j in actions.values())
    stop = sum(j < 0 and a >= 0 for a, v, e, j in actions.values())
    guess, route = execute(actions, table, mode, fits)
    hit = guess == y
    same = (route == path).all(axis=1)
    n = (route >= 0).sum(axis=1)

    def measure(i):
        return dict(
            total=len(hit[i]),
            right=int(hit[i].sum()),
            ordered=int(same[i].sum()),
            success=int((hit & same)[i].sum()),
            reads=int(n[i].sum()),
        )

    return dict(
        prefixes=len(length),
        buttons=len(err),
        max_err=float(err.max()),
        sum_err=float(err.sum()),
        max_left=float(length.max()),
        sum_left=float(length.sum()),
        missed_go=go,
        missed_stop=stop,
        held=measure(idx),
        all=measure(slice(None)),
    )


def experiment(job):
    layout, new, f = job
    x, cube, idx, y, path = inputs(layout, new)
    truth = (y.reshape((4,) * 7, order="F") > 0).astype(float)
    predicted = (cube > 0).astype(float)
    errors = int(np.count_nonzero(truth != predicted))
    by_depth = reference(x, path)
    first = f[0]["seed"]
    methods = [
        (m, k, [params(r) for r in rows]) for m, k, rows in groups(f) if k in ("gate", "discrete")
    ]
    out = dict(layout=layout, errors=errors)
    for name, grid in [("predicted", predicted), ("exact", truth)]:
        if name == "exact" and not errors:
            out["identical"] = True
            continue
        actions = item_actions(methods, by_depth, grid, first)
        d = {}
        for key, a in actions.items():
            tag, mode, seed = key.split("-")
            units = next(v for m, k, v in methods if m == mode and k == tag)
            if seed != "mean":
                units = [units[int(seed) - first]]
            d[key] = metrics(a, y, path, idx, grid, mode, units)
        out[name] = d
    return out


def suite(f, new, jobs=8):
    with ProcessPoolExecutor(jobs) as pool:
        return list(pool.map(experiment, [(j, new if j in NEW else {}, f) for j in OLD + NEW]))


def summary(rows):
    for cohort in (OLD, NEW):
        print("From", cohort[0])
        for key in rows[0]["predicted"]:
            a = [r["predicted"][key] for r in rows if r["layout"] in cohort]
            print(
                key,
                *[sum(v["held"][j] for v in a) for j in ("total", "right", "success")],
                sum(v["all"]["success"] for v in a),
                *[
                    sum(v[j] for v in a)
                    for j in ["prefixes", "buttons", "missed_go", "missed_stop"]
                ],
                *[
                    round(sum(v[j] for v in a) / sum(v[k] for v in a), 6)
                    for j, k in [("sum_err", "buttons"), ("sum_left", "prefixes")]
                ],
                *[round(max(v[j] for v in a), 6) for j in ["max_err", "max_left"]],
            )


if __name__ == "__main__":
    out = suite(read(), read("predictors"))
    summary(out)
    (ROOT / "data" / "routes.json").write_text(json.dumps(out, indent=1) + "\n")
