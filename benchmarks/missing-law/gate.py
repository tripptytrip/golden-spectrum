"""A single decision at a target-specific setting, using new matched data."""

import csv
import hashlib
import json

import numpy as np

from design import DATA, NOISE, PAIRS, ROOT, moments, shape
from detector import forward, pair_info, read_model
from predict import check_freeze
from relation import SIGNS, X, affine, bump, predict_at

TEST_X = np.r_[X[:9], 88.0]
GATES = ("network", "surprise")


def cases(is_test):
    for k, pair in enumerate(PAIRS):
        for j, (n, sd) in enumerate(NOISE):
            for b in pair:
                rng = np.random.default_rng([231226837, int(is_test), k, j, b])
                size = 200 if is_test else 1999
                level = rng.uniform(np.log(10), np.log(100), (size, 1))
                h = np.exp(rng.uniform(np.log(0.15), np.log(1.45), (size, 1)))
                mu = level + h * shape(X, b)
                eps = rng.normal(0, sd, (size, len(X), n))
                yield k, j, b, mu, eps


def inputs(k, n, x, y, v):
    """Recompute the original features at the ten specified settings."""
    assert len(x) == y.shape[1] == 10
    se = np.sqrt(v.mean(1)).clip(min=1e-10)
    cols = [np.ones(len(y)), np.full(len(y), np.log(n)), np.log(se)]
    surprises = []
    errors = []
    future = []
    for b in PAIRS[k]:
        u = shape(x, b)
        centered = u - u.mean()
        h = ((y - y.mean(1, keepdims=True)) * centered).sum(1) / (centered**2).sum()
        a = y.mean(1) - h * u.mean()
        residual = (y - a[:, None] - h[:, None] * u) / se[:, None]
        cols.append(np.arcsinh(h / se))
        cols.extend(np.arcsinh(residual).T)
        errors.append((residual**2).sum(1))
        future.append(a + h * shape(176.0, b))
        # How surprising is the tenth setting if we fit the first nine?
        base = u[:9]
        centered = base - base.mean()
        ss = (centered**2).sum()
        z = y[:, :9]
        offset = u[-1] - base.mean()
        pred = z.mean(1) + ((z - z.mean(1, keepdims=True)) * centered).sum(1) / ss * offset
        pred_se = np.sqrt(v[:, :9].mean(1) * (1 + 1 / 9 + offset**2 / ss))
        surprises.append(np.abs(y[:, 9] - pred) / pred_se)
    which = np.argmin(np.stack(errors), axis=0)
    baseline = np.column_stack(future)[np.arange(len(y)), which]
    return np.column_stack(cols), np.minimum(*surprises), baseline


def scores(k, j, data, w):
    assert data.shape[1] == 10
    raw = moments(data)
    x, surprise, baseline = inputs(k, NOISE[j][0], TEST_X, *raw)
    return np.column_stack([forward(x, w), surprise]), baseline


def calibrate(w):
    cut = {}
    null = {}
    for k, j, b, mu, eps in cases(False):
        logs = mu[:, :, None] + eps
        stats, _ = scores(k, j, logs[:, [0, 1, 2, 3, 4, 5, 6, 7, 8, 10]], w)
        upper = np.sort(stats, axis=0)[1979]
        null[f"{k}-{j}-{b}"] = upper.tolist()
        key = f"{k}-{j}"
        cut[key] = np.maximum(cut.get(key, -np.inf), upper)
    return cut, null


def rows(w, cut):
    for k, j, b, mu, eps in cases(True):
        n = NOISE[j][0]
        original = mu[:, :, None] + eps
        raw = moments(original[:, :10])
        same = inputs(k, n, X[:10], *raw)[0]
        assert np.allclose(same, pair_info(k, n, *raw)[0], rtol=1e-10, atol=1e-10)
        for s, sign in zip((-1, 0, 1), SIGNS, strict=True):
            readings = (mu + s * bump(X, b))[:, :, None] + eps
            assert np.array_equal(readings[:, :10], original[:, :10])
            data = readings[:, [0, 1, 2, 3, 4, 5, 6, 7, 8, 10]]
            means = data.mean(-1)
            stats, base = scores(k, j, data, w)
            assert np.allclose(base, predict_at(TEST_X, means, k)[0], rtol=1e-10, atol=1e-10)
            fired = stats > cut[f"{k}-{j}"]
            direct = affine(means[:, :9], means[:, 9])
            actual = readings[:, 11].mean(1)
            for i in range(len(means)):
                yield [
                    k,
                    j,
                    b,
                    i,
                    n,
                    sign,
                    *stats[i],
                    *fired[i].astype(int),
                    base[i],
                    direct[i],
                    actual[i],
                ]


def report(rows):
    def mean_error(values):
        return float(np.abs(values - target).mean())

    base, direct, target = np.asarray(
        [[float(r[name]) for name in ("base", "direct", "check")] for r in rows]
    ).T
    summary = dict(n=len(rows), base=mean_error(base), direct=mean_error(direct))
    for method in GATES:
        flags = np.asarray([r[method] == "1" for r in rows])
        summary[method] = dict(n=int(flags.sum()), mae=mean_error(np.where(flags, direct, base)))
    return summary


def main():
    check_freeze()
    for line in (ROOT / "gate.sha256").read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    w, _ = read_model(DATA / "model.json")
    cut, null = calibrate(w)
    dest = DATA / "gate.csv"
    with dest.open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "pair",
                "regime",
                "beta",
                "id",
                "n",
                "sign",
                "logit",
                "error",
                *GATES,
                "base",
                "direct",
                "check",
            ]
        )
        writer.writerows(rows(w, cut))
    with dest.open() as f:
        data = list(csv.DictReader(f))
    results = {}
    for n in ("all", "4", "20"):
        results[n] = {}
        for key, plain in (("plain", True), ("hidden", False)):
            r = report(
                [
                    row
                    for row in data
                    if (row["sign"] == "plain") == plain and (n == "all" or row["n"] == n)
                ]
            )
            results[n][key] = r
            print(n, key, r)
    obj = dict(results=results, cutoffs={k: v.tolist() for k, v in cut.items()}, by_truth=null)
    (DATA / "gate.json").write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
