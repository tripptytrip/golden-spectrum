"""Learn two shared discrete attention decisions with a common value network."""

import json
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from game import ROOT, Adam, practice
from learn import free_sample, init, weights

BITS = np.array(list(product([0, 1], repeat=2)))


def pool(x, offered, policy):
    axes = tuple(j + 1 for j, f in enumerate(offered) if not policy[f])
    return x.mean(axis=axes).reshape(len(x), -1)


def features(x, offered, values):
    return np.stack([weights(values, pool(x, offered, g))[0] for g in BITS])


def probs(logits):
    p = 1 / (1 + np.exp(-logits))
    return p, np.where(BITS, p, 1 - p).prod(axis=1)


def loss_grad(par, z, price, act, reward):
    logits, v, s = par
    p, q = probs(logits)
    scores = z @ v + price[None, :, None] * s
    b = len(price)
    err = scores[:, np.arange(b), act] - reward
    pieces = (err * err).mean(axis=1) / 2
    loss = pieces @ q
    dl = (pieces * q) @ (BITS - p)
    d = np.zeros_like(scores)
    d[:, np.arange(b), act] = err * q[:, None] / b
    return loss, [dl, z.reshape(-1, len(v)).T @ d.reshape(-1, 2), price @ d.sum(axis=0)]


def fit(spec, steps=12000, batch=128, segments=12):
    mode, seed = spec
    w = practice(seed + 10000)
    rng = np.random.default_rng(seed)
    p = init(rng, segments)
    p[0] = np.zeros(2)
    binary = Adam(p[:1])
    value = Adam(p[1:])
    trace = []
    for it in range(steps):
        n, k = [(3, 2), (3, 2), (4, 2), (4, 3)][it % 4]
        x, offered, price, a, r = free_sample(rng, w, mode, n, k, batch)
        h = features(x, offered, p[1])
        loss, deriv = loss_grad(p, h, price, a, r)
        binary.update(deriv[:1], 0.02 * (1 - it / steps) + 0.000025)
        value.update(deriv[1:], 0.01 * (1 - it / steps) + 0.0001)
        if (it + 1) % 1000 == 0:
            trace.append([it + 1, probs(p[0])[0].tolist(), float(loss)])
    bits = (p[0] > 0).astype(float)
    return dict(
        kind="discrete",
        mode=mode,
        seed=seed,
        logits=p[0].tolist(),
        params=[bits.tolist(), p[1].tolist(), p[2].tolist()],
        forecaster=w.tolist(),
        trace=trace,
    )


def suite(jobs=8):
    with ProcessPoolExecutor(jobs) as pool:
        out = []
        for r in pool.map(fit, product(("one", "two"), range(401, 411))):
            print(r["seed"], r["mode"], r["params"][0], np.array(r["logits"]).round(2), flush=True)
            out.append(r)
    return out


if __name__ == "__main__":
    out = suite()
    (ROOT / "data" / "discrete.json").write_text(json.dumps(out, indent=1) + "\n")
