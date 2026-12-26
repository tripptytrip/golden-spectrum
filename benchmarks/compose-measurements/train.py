"""Fitting a shared continuous update from endpoint outcomes on chains of length at most two."""

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SCALE = 1000
WIDTH = 24
ALPHABET = np.array([[1 if i & (1 << j) else -1 for j in range(4)] for i in range(16)])
SEEDS = range(3)


def samples(rng, count, steps):
    # These are hidden experimental conditions. The learner only gets observations and outcome.
    kind = rng.integers(0, 3, (count, steps))
    record = rng.integers(1, 15, (count, steps))
    record[kind == 0] = 15
    record[kind == 1] = 0
    start = rng.choice([-1, 1], size=count)
    sign = start.copy()
    for h in kind.T:
        sign = np.where(h == 0, sign, np.where(h == 1, -sign, rng.choice([-1, 1], size=count)))
    return ALPHABET[record], (sign == start).astype(float) * 2 - 1


def init(rng):
    return [
        rng.normal(0, 0.45, (5, WIDTH)),
        rng.normal(0, 0.1, WIDTH),
        rng.normal(0, 0.1, WIDTH),
        np.zeros(1),
    ]


def evaluate(w, bits, outcomes, deriv=False):
    a, b, c, d = w
    s = np.ones(len(bits))
    cache = []
    for event in bits.transpose(1, 0, 2):
        x = np.column_stack((s, event))
        h = np.maximum(0.0, x @ a + b)
        s = h @ c + d[0]
        cache.append((x, h))
    if not deriv:
        return float(np.mean((s - outcomes) ** 2))
    g = 2 * (s - outcomes) / len(s)
    dw = [np.zeros_like(p) for p in w]
    for x, h in reversed(cache):
        dh = (g[:, None] * c) * (h > 0)
        dw[0] += x.T @ dh
        dw[1] += dh.sum(axis=0)
        dw[2] += h.T @ g
        dw[3] += g.sum()
        g = dh @ a[0]
    return dw


def gradient_test():
    rng = np.random.default_rng(261226100)
    w = init(rng)
    for level in (1, 2):
        x, y = samples(rng, 61, level)
        for i, grad in enumerate(evaluate(w, x, y, True)):
            v = rng.normal(size=grad.shape)
            hi, lo = w.copy(), w.copy()
            hi[i], lo[i] = w[i] + v * 1e-6, w[i] - v * 1e-6
            deriv = (evaluate(hi, x, y) - evaluate(lo, x, y)) / 2e-6
            assert abs(deriv - (grad * v).sum()) < 1e-6


def fit(seed, limit):
    rng = np.random.default_rng([261226101, seed])
    w = init(rng)
    valid = [samples(np.random.default_rng([261226102, i]), 8192, i) for i in range(1, limit + 1)]
    m = [np.zeros_like(p) for p in w]
    v = [np.zeros_like(p) for p in w]
    curve = []
    best = np.inf
    for step in range(1, 1601):
        x, y = samples(rng, 256, 1 + step % limit)
        dw = evaluate(w, x, y, True)
        lr = 0.003 if step <= 1000 else 0.0006
        for i, g in enumerate(dw):
            m[i] = 0.9 * m[i] + 0.1 * g
            v[i] = 0.999 * v[i] + 0.001 * g * g
            w[i] -= lr * (m[i] / (1 - 0.9**step)) / (np.sqrt(v[i] / (1 - 0.999**step)) + 1e-8)
        if step % 40 == 0:
            q = [np.rint(p * SCALE).astype(int) for p in w]
            err = float(np.mean([evaluate([p / SCALE for p in q], *batch) for batch in valid]))
            curve.append([step, err])
            if err < best:
                best = err
                weights = [p.tolist() for p in q]
                at = step
    print(
        "training depth",
        limit,
        "seed",
        seed,
        "selected step",
        at,
        "validation",
        round(best, 6),
        flush=True,
    )
    return dict(seed=seed, step=at, validation=best, curve=curve, weights=weights)


def main():
    gradient_test()
    runs = {}
    for depth in (1, 2):
        fits = [fit(seed, depth) for seed in SEEDS]
        runs[str(depth)] = dict(selected=int(np.argmin([f["validation"] for f in fits])), fits=fits)
    obj = dict(
        scale=SCALE, width=WIDTH, parameters=7 * WIDTH + 1, training_examples=1600 * 256, runs=runs
    )
    (DATA / "model.json").write_text(json.dumps(obj, allow_nan=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
