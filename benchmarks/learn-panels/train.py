"""Two ordinary binary readings per link. No reference designs in the training loop."""

import json
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "data"
WIDTH = 12
BATCH = 1024
STEPS = 1500
PRICE = 1 / 3
SWAP = [0, 2, 1, 3]
CONDITIONS = (
    ("three_quarters", 0.75, True),
    ("half", 0.5, True),
    ("quarter", 0.25, True),
    ("untied", 0.75, False),
)


def init(rng, k, outputs):
    # Equal initial action probabilities for every input.
    return [
        rng.normal(0, 1, (k, WIDTH)),
        rng.normal(0.25, 0.3, WIDTH),
        np.zeros((WIDTH, outputs)),
        np.zeros(outputs),
    ]


def adam(w):
    v = [np.zeros_like(a) for a in w]
    z = [np.zeros_like(a) for a in w]

    def ascent(gradient, t):
        lr = 0.015 if t <= 1000 else 0.005
        for k, g in enumerate(gradient):
            v[k] = 0.9 * v[k] + 0.1 * g
            z[k] = 0.999 * z[k] + 0.001 * g * g
            w[k] += lr * (v[k] / (1 - 0.9**t)) / (np.sqrt(z[k] / (1 - 0.999**t)) + 1e-8)

    return ascent


def mlp(w, x):
    a, b, c, d = w
    h = np.maximum(0.0, x @ a + b)
    return h, h @ c + d


def derivative(w, x, h, dz):
    dh = (dz @ w[2].T) * (h > 0)
    return [x.T @ dh, dh.sum(axis=0), h.T @ dz, dz.sum(axis=0)]


def softmax(logits, greedy):
    if greedy:
        p = (logits == logits.max(axis=1, keepdims=True)).astype(float)
    else:
        p = np.exp(logits - logits.max(axis=1, keepdims=True))
    return p / p.sum(axis=1, keepdims=True)


def states(n):
    # Compute the network once for each possible input in the minibatch.
    i, j = np.indices((n + 1, n + 1)).reshape(2, -1)
    return np.column_stack([i, j]) / n, j * (n + 1) + i


def samples(rng, n, size, rate):
    # Positions are indexed by the uniformly random order of visiting the links.
    i = rng.integers(0, n, size)
    j = rng.integers(0, n - 1, size)
    j += j >= i
    even = rng.random(size) < rate
    f = rng.integers(0, 2, (size, 2), dtype=np.int8)
    g = np.where(even[:, None], f, 1 - f)
    return i, j, f[:, 0] + 2 * f[:, 1], g[:, 0] + 2 * g[:, 1]


def run(w, rng, n, num, rate, sym, greedy=False):
    x, rev = states(n)
    h, z = mlp(w, x)
    if sym:
        z = (z + z[rev][:, SWAP]) / 2
    prob = softmax(z, greedy)
    cdf = prob.cumsum(axis=1)
    u = rng.random((n, num))
    s = np.zeros(num, dtype=int)
    policy = np.empty((n, num), dtype=int)
    ids = np.empty_like(policy)
    for t in range(n):
        act = (u[t] >= cdf[s, 0]).astype(int) + (u[t] >= cdf[s, 1]) + (u[t] >= cdf[s, 2])
        policy[t] = act
        ids[t] = s * 4 + act
        s += (act & 1) * (n + 1) + (act >> 1)
    # Only the environment evaluates the actions on the new pair of specimens.
    i, j, f, g = samples(rng, n, num, rate)
    cols = np.arange(num)
    hit = ((policy[i, cols] & f) | (policy[j, cols] & g)) != 0
    cost = s // (n + 1) + s % (n + 1)
    reward = hit.astype(float) - PRICE * cost / n
    info = (float(reward.mean()), int(hit.sum()), int(cost.sum()))
    if greedy:
        return info
    norm = (reward - reward.mean()) / (num - 1)
    g = np.bincount(ids.ravel(), weights=np.tile(norm, n), minlength=len(x) * 4).reshape(-1, 4)
    grad = g - prob * g.sum(axis=1, keepdims=True)
    if sym:
        grad = (grad + grad[rev][:, SWAP]) / 2
    return info, derivative(w, x, h, grad)


def fit(seed, rate, sym):
    rng = np.random.default_rng([261226901, seed])
    w = init(rng, 2, 4)
    update = adam(w)
    best = -float("inf")
    costs = 0
    curve = []
    for t in range(STEPS + 1):
        if t:
            n = [8, 10, 12][(t - 1) % 3]
            stats, grad = run(w, rng, n, BATCH, rate, sym)
            costs += stats[2]
            update(grad, t)
        if t % 100 == 0:
            # Common validation draws for every checkpoint. Later checkpoints win exact ties.
            measure = run(w, np.random.default_rng(261226902), 14, 8192, rate, sym, True)
            curve.append([t, *measure])
            if t and measure[0] >= best:
                best = measure[0]
                result = dict(seed=seed, step=t, reward=best, weights=[a.tolist() for a in w])
    return dict(
        **result, curve=curve, training_reads=costs, validation_reads=sum(r[-1] for r in curve)
    )


def main():
    runs = {}
    for name, rate, sym in CONDITIONS:
        fits = []
        for seed in range(3):
            f = fit(seed, rate, sym)
            fits.append(f)
            print(name, seed, f["step"], f["reward"], f["curve"][0][1], flush=True)
        runs[name] = dict(
            rate=rate,
            symmetric=sym,
            selected=max(range(3), key=lambda i: fits[i]["reward"]),
            fits=fits,
        )
    obj = dict(batch=BATCH, steps=STEPS, price=PRICE, width=WIDTH, validation_size=8192, runs=runs)
    (DATA / "pilots.json").write_text(json.dumps(obj, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
