"""Shared attention on the colours of complete records. No evaluator imports."""

import numpy as np

from game import Adam, play, practice


def softmax(logits):
    ex = np.exp(logits - logits.max(axis=-1, keepdims=True))
    return ex / ex.sum(axis=-1, keepdims=True)


def attend(logits, offered, x):
    # One shared score per (in offer?, query colour, record colour).
    # Applying the same attention separately along each axis is equivalent
    # to a single dense attention matrix whose entries are products.
    kernel = softmax(logits) if logits.ndim == 3 else channel(logits)
    y = x
    cache = []
    for j, flag in enumerate(offered):
        u = np.moveaxis(y, j + 1, -1)
        y = np.moveaxis(u @ kernel[flag].T, -1, j + 1)
        cache.append((u, flag))
    return y.reshape(len(x), -1), (kernel, cache, logits.ndim)


def back_attend(state, d):
    kernel, cache, dim = state
    grad = np.zeros_like(kernel)
    y = d.reshape(cache[0][0].shape)
    for j in reversed(range(len(cache))):
        u, flag = cache[j]
        e = np.moveaxis(y, j + 1, -1)
        grad[flag] += e.reshape(-1, 4).T @ u.reshape(-1, 4)
        y = np.moveaxis(e @ kernel[flag], -1, j + 1)
    if dim == 1:
        return (grad * (np.eye(4) - 0.25)).sum(axis=(1, 2))
    return kernel * (grad - (grad * kernel).sum(-1, keepdims=True))


def knots(v, t):
    # A piecewise-linear unit with learned heights on a regular grid.
    z = t * (len(v) - 1)
    k = np.minimum(z.astype(int), len(v) - 2)
    return k, z - k


def weights(v, t):
    k, a = knots(v, t)
    b, n = k.shape
    idx = (k + len(v) * np.arange(b)[:, None]).ravel()
    count = b * len(v)
    z = np.bincount(idx, weights=(1 - a).ravel(), minlength=count) + np.bincount(
        idx + 1, weights=a.ravel(), minlength=count
    )
    return z.reshape(b, -1) / n, (k, a, v)


def forward(params, x, offered, price):
    w, v, s = params
    t, state = attend(w, offered, x)
    h, cache = weights(v, t)
    return h @ v + price[:, None] * s, (state, cache, h, price)


def backward(info, d):
    state, (k, _, v), h, price = info
    dt = np.zeros_like(k, dtype=float)
    for j in range(2):
        dt += np.diff(v[:, j])[k] * d[:, j, None]
    dt *= (len(v) - 1) / k.shape[1]
    return [back_attend(state, dt), h.T @ d, price @ d]


def init(rng, segments):
    logits = rng.normal(0, 0.35, (2, 4, 4))
    # Independently initialised smooth readouts with no preferred price.
    values = rng.normal(size=(segments + 1, 2)).cumsum(axis=0) * 0.02 + 0.5
    return [logits, values, np.zeros(2)]


def bid(params, x, offered):
    y, _ = forward(params, x, offered, np.zeros(len(x)))
    return (y[:, 1] - y[:, 0]) / (params[2][0] - params[2][1])


def make_grid(rng, n, batch):
    # Choose a random subset of the available readings. The positions not
    # drawn repeat the same record. They carry no information about the offer.
    positions = np.indices((4,) * n).reshape(n, -1)
    use = rng.random((batch, n)) < rng.uniform(0, 1, (batch, 1))
    code = (use * 4 ** np.arange(n)) @ positions
    bit = rng.random((batch, 4**n)) < rng.random((batch, 1))
    full = bit[np.arange(batch)[:, None], code]
    return full.reshape((batch,) + (4,) * n).astype(float)


def free_sample(rng, w, mode, n, k, batch):
    x = make_grid(rng, n, batch)
    rows, size = 4 ** (n - k), 4**k
    a = x.reshape(batch, rows, size).sum(-1).astype(int)
    price, action, reward = play(rng, a, size, w, mode)
    return x, [0] * (n - k) + [1] * k, price, action, reward


def channel(z):
    # The same learnable interpolation in both roles.
    return 0.25 + z[:, None, None] * (np.eye(4) - 0.25)


def fit_gate(seed, mode, steps=12000, batch=128, segments=12, ablation="none", cb=None, raw=False):
    w = practice(seed + 10000)
    rng = np.random.default_rng(seed)
    p = init(rng, segments)
    if not raw:
        p[0] = np.full(2, 0.5)
    opt = Adam(p[:1])
    val = Adam(p[1:])
    trace = []
    for it in range(steps):
        n, k = [(3, 2), (3, 2), (4, 2), (4, 3)][it % 4]
        x, offered, price, a, r = free_sample(rng, w, mode, n, k, batch)
        if ablation == "shuffle":
            x = rng.permutation(x, axis=0)
        if ablation == "mask":
            offered = [0] * n
        pred, state = forward(p, x, offered, price)
        d = np.zeros_like(pred)
        ix = np.arange(batch), a
        d[ix] = (pred[ix] - r) / batch
        dw, dv, ds = backward(state, d)
        opt.update([dw], (0.025 if raw else 0.009) * (1 - it / steps) + 0.000025)
        if not raw:
            p[0][:] = np.clip(p[0], 0, 1)
        val.update([dv, ds], 0.01 * (1 - it / steps) + 0.0001)
        if (it + 1) % 1000 == 0:
            trace.append([it + 1, p[0].tolist(), float(batch * (d * d).sum())])
            if cb:
                cb(it + 1, p)
    return p, w, trace
