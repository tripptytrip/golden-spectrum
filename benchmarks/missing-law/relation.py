"""Predict at a new target from a law relating sizes, including hidden alternatives."""

import csv
import hashlib
import json

import numpy as np

from design import DATA, NOISE, PAIRS, ROOT, SIZES, moments, shape
from detector import GRID, forward, pair_info, read_model
from predict import check_freeze

X = np.r_[SIZES[:9], 96.0, 88.0, 176.0]
IX = [i for i, x in enumerate(X[:9]) if 2 * x in X[:9]]
IY = [list(X[:9]).index(2 * X[i]) for i in IX]
POLICIES = ("pair96", "free96", "pair88", "free88", "doubled")
SIGNS = ("minus", "plain", "plus")


def bump(x, beta):
    t = np.log2(x / 88)
    return 0.5 * (x / 88) ** beta * np.maximum(0, 1 - ((t - np.rint(t)) / 0.1) ** 2) ** 2


def affine(initial, anchor):
    assert len(IX) == 6 and initial.shape[1] == 9
    x, y = initial[:, IX], initial[:, IY]
    v = x - x.mean(1, keepdims=True)
    q = (v * (y - y.mean(1, keepdims=True))).sum(1) / (v * v).sum(1)
    return y.mean(1) + q * (anchor - x.mean(1))


def predict_at(x, observed, k):
    """Profile the free exponent and the better original candidate at arbitrary settings."""
    assert len(x) == observed.shape[1] == 10 and 176.0 not in x
    grid = shape(x, GRID[:, None])
    axis = grid - grid.mean(1, keepdims=True)
    normalized = axis / np.linalg.norm(axis, axis=1)[:, None]
    centered = observed - observed.mean(1, keepdims=True)
    score = (centered @ normalized.T) ** 2
    best = score.argmax(1)
    j = best.clip(1, len(GRID) - 2)
    left, mid, right = score[np.arange(len(observed))[:, None], j[:, None] + np.arange(-1, 2)].T
    off = 0.5 * (right - left) / np.maximum(2 * mid - left - right, 1e-20)
    beta = GRID[best] + np.where(j == best, off.clip(-0.5, 0.5), 0) * (GRID[1] - GRID[0])
    indices = np.array([np.abs(GRID - b).argmin() for b in PAIRS[k]])
    assert np.array_equal(GRID[indices], PAIRS[k])
    old = GRID[indices[score[:, indices].argmax(1)]]

    def refit(b):
        u = shape(x, b[:, None])
        v = u - u.mean(1, keepdims=True)
        h = (v * centered).sum(1) / (v * v).sum(1)
        return observed.mean(1) + h * (shape(176.0, b) - u.mean(1))

    return refit(old), refit(beta)


def simulate(k, j, beta, w, threshold):
    rng = np.random.default_rng([231226833, k, j, beta])
    n, sd = NOISE[j]
    size = 200
    level = rng.uniform(np.log(10), np.log(100), (size, 1))
    h = np.exp(rng.uniform(np.log(0.15), np.log(1.45), (size, 1)))
    center = level + h * shape(X, beta)
    noise = rng.normal(0, sd, (size, len(X), n))
    observed = center[:, :, None] + noise
    obs = moments(observed[:, :9])
    features = pair_info(k, n, *obs)[0]
    flags = forward(features, w) > threshold[f"{k}-{j}"][0]
    with96 = predict_at(X[:10], observed[:, :10].mean(-1), k)
    shift = bump(X, beta)
    assert np.array_equal(shift[:10], np.zeros(10))
    assert np.array_equal(shift[10:], [0.5, 0.5 * 2**beta])
    assert np.allclose(bump(X * 2, beta), 2**beta * shift, rtol=1e-13, atol=1e-13)
    for s, sign in zip((-1, 0, 1), SIGNS, strict=True):
        true = center + s * shift
        assert np.allclose(affine(true[:, :9], true[:, 10]), true[:, 11], atol=1e-10, rtol=0)
        readings = true[:, :, None] + noise
        assert np.array_equal(readings[:, :10], observed[:, :10])
        anchor = readings[:, 10, :].mean(-1)
        with88 = predict_at(np.r_[X[:9], 88.0], np.column_stack([obs[0], anchor]), k)
        direct = affine(obs[0], anchor)
        preds = np.column_stack([*with96, *with88, direct])
        assert np.isfinite(preds).all()
        check = readings[:, 11, :].mean(-1)
        for i, row in enumerate(preds):
            yield [k, j, beta, i, n, sign, int(flags[i]), *row, check[i]]


def summary(rows):
    groups = {}
    for r in rows:
        key = (r["pair"], r["regime"], r["beta"], r["id"])
        groups.setdefault(key, {})[r["sign"]] = r
    methods = {}
    for s in ("plain", "hidden"):
        signs = ("plain",) if s == "plain" else ("minus", "plus")
        loss = np.array(
            [
                [[abs(float(g[sign][p]) - float(g[sign]["check"])) for p in POLICIES] for sign in signs]
                for g in groups.values()
            ]
        ).mean(1)
        methods[s] = {}
        for i, p in enumerate(POLICIES):
            delta = loss[:, i] - loss[:, -1]
            methods[s][p] = dict(
                mae=float(loss[:, i].mean()),
                median=float(np.median(loss[:, i])),
                better_by_doubling=int((delta > 0).sum()),
                tie=int((delta == 0).sum()),
            )
    return dict(n=len(groups), alarms=sum(int(g["plain"]["alarm"]) for g in groups.values()), **methods)


def main():
    check_freeze()
    for line in (ROOT / "relation.sha256").read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    w, threshold = read_model(DATA / "model.json")
    path = DATA / "target.csv"
    with path.open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["pair", "regime", "beta", "id", "n", "sign", "alarm", *POLICIES, "check"])
        for k, pair in enumerate(PAIRS):
            for j in range(len(NOISE)):
                for beta in pair:
                    writer.writerows(simulate(k, j, beta, w, threshold))
    with path.open() as f:
        rows = list(csv.DictReader(f))
    results = {"all": summary(rows)}
    for field in ("n", "beta"):
        results[field] = {
            key: summary([r for r in rows if r[field] == key])
            for key in sorted({r[field] for r in rows})
        }
    (DATA / "target.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    for k, g in (("all", results["all"]), *results["n"].items()):
        print(k, g["n"], g["alarms"])
        for sample in ("plain", "hidden"):
            print(
                sample, [(p, round(v["mae"], 4), v["better_by_doubling"]) for p, v in g[sample].items()]
            )


if __name__ == "__main__":
    main()
