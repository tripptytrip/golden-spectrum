"""After training, benchmark the bids on every four-by-four binary table."""

import json

import numpy as np

from game import ROOT
from learn import bid


def read(name="fits"):
    return json.loads((ROOT / "data" / (name + ".json")).read_text())


def params(r):
    return [np.array(a) for a in r["params"]]


def scale(mode):
    return 2 if mode == "one" else 4


def bids(p, mode, x):
    n = x.ndim - 1
    return np.column_stack(
        [scale(mode) * bid(p, x, [int(i == j) for j in range(n)]) for i in range(n)]
    )


def exact(x, mode):
    out = []
    for j in range(1, x.ndim):
        p = x.mean(axis=j)
        g = 2 * np.minimum(p, 1 - p) if mode == "one" else 4 * p * (1 - p)
        out.append(g.reshape(len(x), -1).mean(axis=1))
    return np.column_stack(out)


def table():
    return ((np.arange(65536)[:, None] >> np.arange(16)) % 2).astype(float).reshape(-1, 4, 4)


def groups(fits):
    for mode in ["one", "two"]:
        for kind in dict.fromkeys(r["kind"] for r in fits):
            f = [r for r in fits if r["mode"] == mode and r["kind"] == kind]
            if f:
                yield mode, kind, f


def stats(est, goal, other):
    d = goal[:, 1] - goal[:, 0]
    strict = d != 0
    hit = d * (est[:, 1] - est[:, 0]) > 1e-12
    err = abs(est - goal)
    odd = goal != other
    return dict(
        mae=float(err.mean()),
        worst=float(err.max()),
        other=float(abs(est - other).mean()),
        odd_mae=float(err[odd].mean()),
        odd_other=float(abs(est - other)[odd].mean()),
        constant=float(est[goal == 0].mean()),
        balanced=float(est[goal == 1].mean()),
        total=len(err),
        strict=int(strict.sum()),
        ordered=int(hit.sum()),
        differences=int(odd.sum()),
    )


def study(fits):
    x = table()
    goals = {mode: exact(x, mode) for mode in ("one", "two")}
    out = {}
    for mode, kind, rows in groups(fits):
        goal = goals[mode]
        other = goals["one" if mode == "two" else "two"]
        all_est = []
        for r in rows:
            est = bids(params(r), mode, x)
            all_est.append(est)
            out[f"{kind}-{mode}-{r['seed']}"] = stats(est, goal, other)
        out[f"{kind}-{mode}-mean"] = stats(np.mean(all_est, axis=0), goal, other)
    # Count how often the two genuine rankings differ.
    a, b = (np.sign(g[:, 1] - g[:, 0]) for g in goals.values())
    out["disagree"] = dict(
        strict=int(np.sum(a * b < 0)),
        only_one=int(np.sum((a != 0) & (b == 0))),
        only_two=int(np.sum((a == 0) & (b != 0))),
    )
    return out


def describe(out):
    for k, v in out.items():
        if k == "disagree":
            print(k, v)
        else:
            print(
                k,
                *[
                    round(v[j], 5)
                    for j in ["mae", "worst", "other", "constant", "balanced", "ordered", "strict"]
                ],
            )


if __name__ == "__main__":
    v = study(read())
    describe(v)
    (ROOT / "data" / "scores.json").write_text(json.dumps(v, indent=1) + "\n")
