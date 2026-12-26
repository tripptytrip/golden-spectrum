"""Fitted action values learned from completed calibration episodes."""

import numpy as np

from net import Adam, features, forward, gradient, init
from world import words


def replay(log):
    items, guess, won = log
    label = guess * (2 * won - 1)
    n = items.shape[1]
    # Aggregate unique masked histories. Sums run over compatible records.
    p = 5 ** np.arange(n)
    idx = items @ p
    count = np.bincount(idx, minlength=5**n).reshape((5,) * n)
    credit = np.bincount(idx, weights=label, minlength=5**n).reshape((5,) * n)
    for j in range(n):
        for v in (count, credit):
            a = np.moveaxis(v, j, 0)
            a[4] += a[:4].sum(axis=0)
    count = count.ravel()
    credit = credit.ravel()
    ids = np.flatnonzero(count)
    mask = words(n, 5)[ids]
    unread = mask == 4
    legal = unread.copy()
    available = np.zeros_like(mask, dtype="f")
    for j in range(n):
        s = ids[unread[:, j]]
        available[unread[:, j], j] = sum(count[s - k * p[j]] for k in range(1, 5))
    # With partial logs a particular follow-up may have no examples.
    legal &= available > 0
    y = credit[ids] / count[ids]
    # Pools by random prefix length. No true path information enters these.
    pools = []
    for k in range(n + 1):
        ix = np.where(unread.sum(axis=1) == k)[0]
        if len(ix):
            pools.append(ix)
    return p, count, ids, mask, legal, y.astype("f"), pools, available


def train(log, seed, steps=1800, batch=512, price=0.1, width=96, callback=None):
    rng = np.random.default_rng(seed)
    p, c, ids, mask, legal, y, pools, available = replay(log)
    n = len(p)
    f = features(mask)
    params = init(rng, n, width)
    optim = Adam(params)
    density = c.astype("f")
    all_values = np.zeros_like(density)
    updates = 30
    for t in range(steps):
        if t % updates == 0:
            raw, _ = forward(f, params)
            raw[:, 1:][~legal] = -np.inf
            estimated = np.maximum(abs(raw[:, 0]), raw[:, 1:].max(axis=1)).clip(0, 1)
            all_values[ids] = estimated * density[ids]
            labels = np.zeros_like(raw)
            labels[:, 0] = y
            for j in range(n):
                valid = legal[:, j]
                i = ids[valid]
                labels[valid, 1 + j] = (
                    sum(all_values[i - k * p[j]] for k in range(1, 5)) / available[valid, j] - price
                )
        # Sample a range of partial histories, without a depth target.
        ix = np.concatenate([rng.choice(pool, size=batch // len(pools)) for pool in pools])
        z, st = forward(f[ix], params)
        d = z - labels[ix]
        d[:, 1:] *= legal[ix]
        d[:, 0] *= 3
        grad = gradient(d / len(ix), st, params)
        optim.step(grad, 0.003 * (0.1 + 0.9 * (1 - t / steps)))
        if callback and ((t + 1) % 300 == 0 or t == steps - 1):
            callback(t + 1, params)
    return params
