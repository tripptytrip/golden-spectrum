"""Train only on the three original growth laws, then use new null cases to calibrate."""

import json

import numpy as np

from design import DATA, LOOKS, NOISE, PAIRS, groups, moments
from detector import NAMES, comparison, pair_info


def matrix(split):
    assert split in ("train", "validation")
    xx = []
    yy = []
    for k, j, beta, logs in groups(split):
        y, var = moments(logs)
        for m in LOOKS:
            x, _, _ = pair_info(k, NOISE[j][0], y[:, :m], var[:, :m])
            xx.append(x)
            yy.append(np.full(len(x), float(beta not in PAIRS[k])))
    return np.vstack(xx), np.concatenate(yy)


def init(rng, d):
    w = []
    for i, j in ((d, 48), (48, 24), (24, 1)):
        w.extend([rng.normal(0, np.sqrt(2 / i), (i, j)), np.zeros(j)])
    return w


def loss(x, y, w, gradient=False):
    a = np.maximum(x @ w[0] + w[1], 0)
    b = np.maximum(a @ w[2] + w[3], 0)
    z = (b @ w[4] + w[5])[:, 0]
    value = np.mean(np.logaddexp(0, z) - z * y)
    if not gradient:
        return value
    g = ((1 / (1 + np.exp(-z.clip(-200, 200)))) - y)[:, None] / len(x)
    db = (g @ w[4].T) * (b > 0)
    da = (db @ w[2].T) * (a > 0)
    return [x.T @ da, da.sum(axis=0), a.T @ db, db.sum(axis=0), b.T @ g, g.sum(axis=0)]


def gradcheck():
    rng = np.random.default_rng(83248)
    w = init(rng, 5)
    x = rng.normal(size=(27, 5))
    y = rng.integers(0, 2, size=len(x))
    for j, (p, grad) in enumerate(zip(w, loss(x, y, w, True), strict=True)):
        d = rng.normal(size=p.shape)
        low = w.copy()
        low[j] = p - d * 1e-6
        high = w.copy()
        high[j] = p + d * 1e-6
        assert abs((loss(x, y, high) - loss(x, y, low)) / 2e-6 - (grad * d).sum()) < 1e-6


def fit():
    gradcheck()
    x, y = matrix("train")
    v, truth = matrix("validation")
    mu = x.mean(0)
    scale = x.std(0).clip(min=0.05)
    x = np.clip((x - mu) / scale, -8, 8)
    v = np.clip((v - mu) / scale, -8, 8)
    rng = np.random.default_rng(231226822)
    w = init(rng, x.shape[1])
    a = [np.zeros_like(p) for p in w]
    b = [np.zeros_like(p) for p in w]
    t = 0
    best = float("inf")
    history = []
    for epoch in range(45):
        lr = 0.002 if epoch < 30 else 0.0007
        order = rng.permutation(len(x))
        for start in range(0, len(x), 256):
            ix = order[start : start + 256]
            t += 1
            for j, g in enumerate(loss(x[ix], y[ix], w, True)):
                a[j] = 0.9 * a[j] + 0.1 * g
                b[j] = 0.999 * b[j] + 0.001 * g * g
                w[j] -= lr * (a[j] / (1 - 0.9**t)) / (np.sqrt(b[j] / (1 - 0.999**t)) + 1e-8)
        current = loss(v, truth, w)
        history.append(float(current))
        if current < best:
            best = current
            saved = [mu, scale, *(p.copy() for p in w)]
    return saved, dict(
        train=len(x) // 2,
        validation=len(v) // 2,
        epoch=int(np.argmin(history)) + 1,
        parameters=sum(p.size for p in w),
        validation_log_loss=history,
    )


def calibrate(model):
    rows = {}
    thresholds = {}
    for k, j, beta, logs in groups("calibration"):
        y, var = moments(logs)
        assert beta in PAIRS[k]
        scores = np.stack([comparison(k, NOISE[j][0], y[:, :m], var[:, :m], model)[0] for m in LOOKS])
        maximum = scores.max(0)
        assert len(maximum) == 1999
        values = np.sort(maximum, axis=0)[1979]
        rows[f"{k}-{j}-{beta}"] = values.tolist()
        key = f"{k}-{j}"
        thresholds[key] = np.maximum(thresholds.get(key, [-np.inf] * len(NAMES)), values).tolist()
    return thresholds, rows


if __name__ == "__main__":
    weights, history = fit()
    thresholds, null = calibrate(weights)
    model = dict(weights=[t.tolist() for t in weights], thresholds=thresholds)
    print("Selected epoch", history["epoch"], "parameters", history["parameters"])
    print("Thresholds", thresholds)
    (DATA / "model.json").write_text(json.dumps(model, separators=(",", ":"), allow_nan=False) + "\n")
    (DATA / "fit.json").write_text(json.dumps(dict(**history, calibration=null), indent=2) + "\n")
