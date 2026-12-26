"""Learn a scalar function of a complete vector as a sum of separable products."""

import numpy as np

from net import Adam


def output(x, w):
    return np.prod(w[np.arange(w.shape[0])[:, None], x.T], axis=0).sum(axis=1)


def loss_grad(x, y, w):
    h = w[np.arange(w.shape[0])[:, None], x.T]
    f = h.prod(axis=0)
    residual = f.sum(axis=1) - y
    forward = h.cumprod(axis=0)
    backward = h[::-1].cumprod(axis=0)[::-1]
    ex = np.empty_like(h)
    ex[0] = backward[1]
    ex[-1] = forward[-2]
    ex[1:-1] = forward[:-2] * backward[2:]
    d = ex * (residual / len(x))[None, :, None]
    masks = (x.T[:, None, :] == np.arange(w.shape[1])[None, :, None]).astype(w.dtype)
    return float(np.mean(residual * residual) / 2), masks @ d


def fit(log, seed, steps=1200, width=24, batch=128, callback=None):
    x, guess, win = log
    assert (x < 4).all()
    y = guess * (2 * win - 1)
    rng = np.random.default_rng(seed)
    w = 0.7 * rng.normal(size=(x.shape[1], 4, width))
    optim = Adam([w])
    for i in range(steps):
        ix = rng.integers(len(y), size=batch)
        _, g = loss_grad(x[ix], y[ix], w)
        optim.step([g], 0.02 * (0.02 + 0.98 * (1.0 - i / steps)))
        if callback and (i + 1) % 200 == 0:
            callback(i + 1, w)
    return w


def records(x, w):
    """Mean, variance when read last, and immediate variance. 4 denotes missing."""
    n, r, k = w.shape
    assert r == 4 and x.shape[1] == n
    rows = np.arange(n)
    unknown = x == 4
    avg = w.mean(1)
    second = (w.transpose(0, 2, 1) @ w) / r
    cov = second - avg[:, :, None] * avg[:, None, :]
    factors = np.concatenate((w, avg[:, None, :]), axis=1)[rows[None, :], x]
    mom = factors[:, :, :, None] * factors[:, :, None, :]
    batch, col = np.where(unknown)
    mom[batch, col] = second[col]
    m = factors.prod(axis=1).sum(axis=1)
    later = np.zeros(x.shape)
    now = np.zeros(x.shape)
    for j in range(n):
        keep = np.where(unknown[:, j])[0]
        if not len(keep):
            continue
        ind = rows[rows != j]
        product = mom[keep[:, None], ind].prod(axis=1)
        later[keep, j] = (product * cov[j]).sum(axis=(1, 2))
        f = factors[keep[:, None], ind].prod(axis=1)
        now[keep, j] = ((f @ cov[j]) * f).sum(axis=1)
    return m, later, now


def train_head(x, y, w, seed=61, steps=600, batch=256, ramp=False):
    """Train solely on terminal utility, sampling the calibrated objects."""
    from world import words

    n = len(w)
    queries = words(n, 5)
    prior = np.zeros(len(queries))
    sens = np.zeros(queries.shape)
    for j in range(0, len(queries), 256):
        sl = slice(j, j + 256)
        prior[sl], sens[sl], _ = records(queries[sl], w)
    rng = np.random.default_rng(seed)
    theta = np.zeros(3)
    opt = Adam([theta])
    log = []
    baseline = 0.0
    for it in range(steps):
        fee = 0.05 * min(1, max(0, (it + 1 - 200) / 200)) if ramp else 0.05
        ix = rng.integers(len(x), size=batch)
        loc = np.full(batch, 5**n - 1)
        active = np.arange(batch)
        total = np.zeros(batch)
        grad = np.zeros((batch, 3))
        for _ in range(n + 1):
            if not len(active):
                break
            state = loc[active]
            fea = np.zeros((len(state), n + 2, 3))
            fea[:, 0, 0] = prior[state]
            fea[:, 1, 0] = -prior[state]
            fea[:, 2:, 1] = sens[state]
            fea[:, 2:, 2] = 1
            score = fea @ theta
            score[:, 2:][queries[state] != 4] = -np.inf
            p = np.exp(score - score.max(axis=1, keepdims=True))
            p /= p.sum(axis=1, keepdims=True)
            chosen = (np.cumsum(p, axis=1)[:, :-1] <= rng.random((len(p), 1))).sum(axis=1)
            grad[active] += fea[np.arange(len(p)), chosen] - (fea * p[:, :, None]).sum(axis=1)
            end = chosen < 2
            stop = active[end]
            total[stop] += 1 - 2 * chosen[end] == y[ix[stop]]
            active = active[~end]
            a = chosen[~end] - 2
            loc[active] -= (4 - x[ix[active], a]) * 5**a
            total[active] -= fee
        assert not len(active)
        opt.step([-((total - baseline)[:, None] * grad).mean(axis=0)], 0.04)
        baseline = 0.9 * baseline + 0.1 * total.mean()
        if it == 0 or (it + 1) % 50 == 0:
            log.append(dict(step=it + 1, score=float(total.mean()), parameters=theta.tolist()))
    return theta, log


def solve(log, layout):
    x, guess, win = log
    y = guess * (2 * win - 1)
    fits = [fit(log, 100 * layout + i) for i in range(3)]
    errors = [float(np.mean((output(x, w) - y) ** 2)) for w in fits]
    return fits[int(np.argmin(errors))], errors
