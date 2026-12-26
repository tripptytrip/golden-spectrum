"""Train using agreement of measured signs. No correct-choice labels are used."""

import json
from time import monotonic

import numpy as np

from net import anonymous, coordinates, init, loss, probs
from world import DATA, old_records

SIZES = (4, 8, 16, 32, 64)
SEEDS = (0, 1, 2)


def random_pairs(rng, k, count):
    # Historical data and future outcomes from unrelated anonymous Gaussian pairs.
    # Correlations and scales are discarded before constructing the network inputs.
    rho = rng.uniform(-1, 1, (count, 1))
    a, b = rng.normal(size=(2, count, k + 1))
    b = rho * a + np.sqrt(1 - rho**2) * b
    history = np.stack([a[:, :k], b[:, :k]], axis=-1)
    history *= np.exp(rng.uniform(-2, 2, (count, 1, 2)))
    return history, (a[:, k] * b[:, k] > 0).astype(float)


def start(f, rng):
    if f == coordinates:
        return init(rng, [2, 48, 48, 32, 1])
    return init(rng, [2, 16, 12]) + init(rng, [12, 12, 1])


def gradcheck():
    rng = np.random.default_rng(83140)
    for f in (coordinates, anonymous):
        w = start(f, rng)
        for b in w[1::2]:
            b += rng.normal(0, 0.1, size=b.shape)
        x, y = random_pairs(rng, 8, 16)
        if f == coordinates:
            x = rng.uniform(1, 250, (16, 2))
        g = f(w, x, (probs(f(w, x)) - y) / len(x))
        for i, p in enumerate(w):
            d = rng.normal(size=p.shape)
            hi = w.copy()
            lo = w.copy()
            hi[i] = p + 1e-6 * d
            lo[i] = p - 1e-6 * d
            actual = (loss(f(hi, x), y) - loss(f(lo, x), y)) / 2e-6
            assert abs(actual - (g[i] * d).sum()) < 1e-6, (f, i, actual, (g[i] * d).sum())


def train(f, seed, train_data, valid):
    clock = monotonic()
    rng = np.random.default_rng([231226852, int(f == anonymous), seed])
    w = start(f, rng)
    mm = [np.zeros_like(v) for v in w]
    vv = [np.zeros_like(v) for v in w]
    timeline = []
    best = float("inf")
    step = 0
    for epoch in range(240 if f == coordinates else 80):
        if f == coordinates:
            all_x, all_y = train_data
            indices = rng.permutation(len(all_x))
            batches = ((all_x[idx], all_y[idx]) for idx in np.array_split(indices, 8))
            lr = 0.003 if epoch < 140 else (0.0008 if epoch < 210 else 0.00018)
        else:
            batches = (random_pairs(rng, k, 192) for _ in range(4) for k in rng.permutation(SIZES))
            lr = 0.002 if epoch < 50 else 0.0004
        for x, y in batches:
            step += 1
            grad = f(w, x, (probs(f(w, x)) - y) / len(x))
            for i, g in enumerate(grad):
                mm[i] = 0.9 * mm[i] + 0.1 * g
                vv[i] = 0.999 * vv[i] + 0.001 * g * g
                w[i] -= lr * (mm[i] / (1 - 0.9**step)) / (np.sqrt(vv[i] / (1 - 0.999**step)) + 1e-8)
        if f == coordinates and (epoch + 1) % 4:
            continue
        value = float(np.mean([loss(f(w, x), y) for x, y in valid]))
        timeline.append([epoch + 1, value])
        if value < best:
            best = value
            kept = [v.tolist() for v in w]
            at = epoch + 1
    print(
        f.__name__,
        seed,
        "parameters",
        sum(v.size for v in w),
        "epoch",
        at,
        "loss",
        best,
        "sec",
        round(monotonic() - clock, 2),
        flush=True,
    )
    return dict(
        seed=seed, parameters=sum(v.size for v in w), epoch=at, loss=best, curve=timeline, weights=kept
    )


def fit():
    gradcheck()
    train_data = old_records(231226850, 4096)
    val = old_records(231226851, 2048)
    rng = np.random.default_rng(231226853)
    val_anonymous = [random_pairs(rng, k, 1024) for k in SIZES]
    model = {}
    for f, v in [(coordinates, [val]), (anonymous, val_anonymous)]:
        entries = [train(f, seed, train_data if f == coordinates else None, v) for seed in SEEDS]
        model[f.__name__] = {"selected": int(np.argmin([e["loss"] for e in entries])), "fits": entries}
    (DATA / "model.json").write_text(json.dumps(model, separators=(",", ":"), allow_nan=False) + "\n")


if __name__ == "__main__":
    fit()
