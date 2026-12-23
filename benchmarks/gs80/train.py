"""Supervised acquisition, NumPy MLP. Only separate training and validation files."""

import gzip
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from network import features, layers, predict, select
from settings import DATA, specs

MODES = ("readings", "bits", "blind")


def load(split):
    assert split in ("train", "valid")
    with gzip.open(DATA / (split + ".jsonl.gz")) as f:
        cases = [json.loads(l) for l in f]
    assert len(cases) == len(list(specs(split))) and all(c["i"] == i for i, c in enumerate(cases))
    return cases


def array(cases, mode):
    x = np.stack([features(row["view"], mode) for row in cases])
    actual = np.array([[int(t == r["truth"]) for t in r["answers"]] for r in cases])
    y = 2 * actual[:, :1] + actual[:, 1:]
    return x, y


def initial(width, rng):
    result = []
    for n, k in ((width, 48), (48, 24), (24, 4)):
        result.extend([rng.standard_normal((n, k)) * np.sqrt(2 / n), np.zeros(k)])
    return result


def backward(data, target, w):
    a, b, p = layers(data, w)
    out = p.copy()
    out[np.arange(len(data)), target] -= 1
    out /= len(data)
    db = (out @ w[4].T) * (b > 0)
    da = (db @ w[2].T) * (a > 0)
    return [data.T @ da, da.sum(0), a.T @ db, db.sum(0), b.T @ out, out.sum(0)]


def gradcheck():
    rng = np.random.default_rng(193)
    x = rng.normal(size=(16, 6))
    y = rng.integers(4, size=16)
    w = initial(x.shape[-1], rng)
    g = backward(x, y, w)

    def loss(ws):
        probs = layers(x, ws)[2]
        return -np.log(probs[np.arange(len(y)), y]).mean()

    for j, param in enumerate(w):
        d = rng.normal(size=param.shape)

        def at(h):
            u = w.copy()
            u[j] = param + h * d
            return loss(u)

        assert abs((at(1e-6) - at(-1e-6)) / 2e-6 - (d * g[j]).sum()) < 1e-6


def fit(train, valid, seed=81223, epochs=48):
    rng = np.random.default_rng(seed)
    x, y = train
    xv, yv = valid
    x = x.reshape(-1, x.shape[-1])
    y = y.reshape(-1)
    mean = x.mean(axis=0)
    scale = np.maximum(x.std(axis=0), 0.02)
    x = np.clip((x - mean) / scale, -6, 6)
    w = initial(x.shape[-1], rng)
    m = [np.zeros_like(t) for t in w]
    v = [np.zeros_like(t) for t in w]
    t = 0
    history = []
    best = float("inf")
    for epoch in range(1, epochs + 1):
        lr = 0.002 * (1 if epoch <= 32 else 0.35)
        perm = rng.permutation(len(x))
        for start in range(0, len(perm), 256):
            ix = perm[start : start + 256]
            grads = backward(x[ix], y[ix], w)
            t += 1
            for j, grad in enumerate(grads):
                m[j] = 0.9 * m[j] + 0.1 * grad
                v[j] = 0.999 * v[j] + 0.001 * grad * grad
                w[j] -= lr * (m[j] / (1 - 0.9**t)) / (np.sqrt(v[j] / (1 - 0.999**t)) + 1e-8)
        p = predict(xv, [mean, scale, *w])
        loss = -np.log(np.maximum(np.take_along_axis(p, yv[..., None], axis=2), 1e-12)).mean()
        history.append(float(loss))
        if loss < best:
            best = loss
            saved = [mean, scale, *(t.copy() for t in w)]
    return saved, history


def metrics(rows, arms):
    names = [r["answers"][a] for r, a in zip(rows, arms, strict=True)]
    return {
        "bought": sum(int(a > 0) for a in arms),
        "runs": sum(r["n"] for r, a in zip(rows, arms, strict=True) if a),
        "correct": sum(r["truth"] == s for r, s in zip(rows, names, strict=True)),
        "wrong": sum(s in r["pair"] and s != r["truth"] for r, s in zip(rows, names, strict=True)),
    }


def calibrate(rows, p):
    baseline = metrics(rows, [1] * len(rows))
    scores = (p[:, :, 1] - p[:, :, 2]) / np.array([r["n"] for r in rows])[:, None]
    curves = []
    for cost in [
        0,
        0.0001,
        0.00025,
        0.0005,
        0.001,
        0.0015,
        0.002,
        0.003,
        0.004,
        0.005,
        0.0075,
        0.01,
        0.015,
        0.02,
        0.03,
        0.05,
        0.10,
        1,
    ]:
        actions = [select(s, cost) for s in scores]
        curves.append(dict(threshold=cost, **metrics(rows, actions)))
    # For validation use stricter margins than the test criterion.
    allowed = [
        r
        for r in curves
        if r["correct"] >= baseline["correct"]
        and r["wrong"] <= baseline["wrong"] + 0.0025 * len(rows)
    ]
    chosen = (
        min(allowed, key=lambda r: (r["runs"], -r["correct"], r["wrong"]))
        if allowed
        else max(curves, key=lambda r: (r["correct"] - 5 * r["wrong"], -r["runs"]))
    )
    return {"baseline": baseline, "calibrated": bool(allowed), "selection": chosen, "curve": curves}


def run(mode):
    train = load("train")
    valid = load("valid")
    x, y = array(train, mode)
    xv, yv = array(valid, mode)
    w, history = fit((x, y), (xv, yv))
    cal = calibrate(valid, predict(xv, w))
    state = dict(threshold=cal["selection"]["threshold"], weights=[v.tolist() for v in w])
    rec = dict(
        dim=x.shape[2],
        parameters=sum(v.size for v in w[2:]),
        validation_loss=history,
        best_epoch=int(np.argmin(history)) + 1,
        **cal,
    )
    return mode, state, rec


if __name__ == "__main__":
    gradcheck()
    with ProcessPoolExecutor(max_workers=3) as pool:
        scores = {}
        weights = {}
        for mode, state, rec in pool.map(run, MODES):
            print(
                mode, rec["dim"], rec["best_epoch"], rec["calibrated"], rec["selection"], flush=True
            )
            weights[mode] = state
            scores[mode] = rec
    (DATA / "weights.json").write_text(
        json.dumps(weights, separators=(",", ":"), allow_nan=False) + "\n"
    )
    (DATA / "training.json").write_text(json.dumps(scores, indent=2, allow_nan=False) + "\n")
