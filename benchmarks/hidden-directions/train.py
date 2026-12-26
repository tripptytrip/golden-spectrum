"""Self-supervised learning on random columns. No orbit or evaluation imports."""

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
PAIR = np.array([[-1.0, -1.0], [-1.0, 1.0], [1.0, -1.0], [1.0, 1.0]])
SEEDS = range(1601, 1621)


def problem(seed):
    rng = np.random.default_rng(seed + 6000)
    old = np.where(rng.random((128, 8)) < 0.5, -1.0, 1.0)
    a, b = np.where(~np.eye(old.shape[1], dtype=bool))
    # Tabulate how many observations of each input value reach each unit.
    assignments = ((old[:, a] > 0) * 2 + (old[:, b] > 0)).astype(int)
    d = np.eye(4)[assignments]
    x = np.column_stack([np.ones(len(old)), old])
    q = np.linalg.qr(x, mode="reduced")[0]
    wide = d.reshape(len(x), -1)
    residual = (wide - q @ (q.T @ wide)).reshape(-1, 4)
    gram = residual.T @ residual / len(residual)
    return gram, old, assignments


def init(seed, width):
    rng = np.random.default_rng(seed)
    return [
        rng.normal(size=(2, width)) * 0.55,
        rng.normal(size=width) * 0.4,
        rng.normal(size=width) / np.sqrt(width),
        np.zeros(1),
    ]


def objective(p, gram, scale=None):
    w, b, v, c = p
    h = np.tanh(PAIR @ w + b)
    linear = h @ v + c
    if scale is None:
        y = np.tanh(linear)
        g = gram @ y
        cost = 1 - y @ g
        dv = -2 * g * (1 - y * y)
    else:
        y = linear
        g = gram @ y
        denom = y @ (scale * y) + 1.0e-8
        reward = (y @ g) / denom
        cost = 1 - reward
        dv = -2 * (g - reward * scale * y) / denom
    dh = (dv[:, None] * v[None, :]) * (1 - h * h)
    return cost, y, [PAIR.T @ dh, dh.sum(0), h.T @ dv, dv.sum(keepdims=True)]


def fit(seed, width=16, steps=600, lr=0.025, revised=False):
    gram, _, ids = problem(seed)
    scale = np.bincount(ids.ravel(), minlength=4) / ids.size if revised else None
    p = init(seed, width)
    moment = [np.zeros_like(w) for w in p]
    squared = [np.zeros_like(w) for w in p]
    history = []
    for t in range(steps + 1):
        cost, ans, grad = objective(p, gram, scale)
        if t in (0, 10, 30, 100, 300, steps):
            history.append({"step": t, "reward": 1 - cost, "answers": ans.tolist()})
        if t == steps:
            break
        for a, m, v, d in zip(p, moment, squared, grad, strict=True):
            m *= 0.9
            m += 0.1 * d
            v *= 0.999
            v += 0.001 * d**2
            a -= lr * (m / (1 - 0.9 ** (t + 1))) / (np.sqrt(v / (1 - 0.999 ** (t + 1))) + 1.0e-8)
    row = {"seed": seed, "trace": history, "weights": [w.tolist() for w in p]}
    if revised:
        row["revised"] = True
    return row


def truth(row, trained=True):
    if trained:
        w, b, v, c = [np.asarray(q) for q in row["weights"]]
        y = np.tanh(PAIR @ w + b) @ v + c
        if not row.get("revised"):
            y = np.tanh(y)
        np.testing.assert_allclose(y, row["trace"][-1]["answers"], atol=1.0e-14)
    else:
        y = np.array(row["trace"][0]["answers"])
    return tuple(int(x > 0) for x in y)


def check(revised=False):
    gram, old, idx = problem(1601)
    params = init(1601, 16)
    scale = np.bincount(idx.ravel(), minlength=4) / idx.size if revised else None
    cost, y, grad = objective(params, gram, scale)
    x = np.column_stack((np.ones(len(old)), old))
    actual = y[idx]
    predicted = x @ np.linalg.lstsq(x, actual, rcond=None)[0]
    norm = np.mean(actual**2) + 1.0e-8 if revised else 1
    assert abs(1 - cost - np.mean((actual - predicted) ** 2) / norm) < 1.0e-12
    count = 0
    for a, g in zip(params, grad, strict=True):
        for i in np.ndindex(a.shape):
            x = a[i]
            amp = 1.0e-5
            a[i] = x + amp
            pos = objective(params, gram, scale)[0]
            a[i] = x - amp
            neg = objective(params, gram, scale)[0]
            a[i] = x
            assert abs((pos - neg) / (2 * amp) - g[i]) < 1.0e-8
            count += 1
    return count


def run(revised=False):
    print("Gradient checks", check(revised))
    rows = [
        fit(i, revised=revised)
        for i in (list(SEEDS) + list(range(2601, 2621)) if revised else SEEDS)
    ]
    for row in rows:
        print(row["seed"], truth(row, False), truth(row), round(row["trace"][-1]["reward"], 6))
    return rows


if __name__ == "__main__":
    (ROOT / "data").mkdir(exist_ok=True)
    for revised, name in [(False, "networks"), (True, "revised")]:
        rows = run(revised)
        (ROOT / "data" / (name + ".json")).write_text(json.dumps(rows, indent=2) + "\n")
