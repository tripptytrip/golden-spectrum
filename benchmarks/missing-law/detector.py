"""An alarm score from the measured portion of a question only."""

import json
from functools import lru_cache

import numpy as np

from design import LOOKS, PAIRS, SIZES, shape

GRID = np.linspace(-0.5, 3, 701)


@lru_cache(None)
def basis(m):
    u = shape(SIZES[:m], GRID[:, None])
    u -= u.mean(axis=1, keepdims=True)
    return (u / np.linalg.norm(u, axis=1)[:, None]).T.copy()


def fit(y, beta):
    m = y.shape[1]
    b = np.broadcast_to(np.asarray(beta).reshape(-1, 1), (len(y), 1))
    u = shape(SIZES[:m], b)
    centered = u - u.mean(axis=1, keepdims=True)
    level = y.mean(axis=1, keepdims=True)
    growth = ((y - level) * centered).sum(1) / (centered**2).sum(1)
    intercept = level[:, 0] - growth * u.mean(1)
    prediction = intercept[:, None] + growth[:, None] * u
    return y - prediction, growth, intercept + growth * shape(SIZES[-1], b[:, 0])


def pair_info(k, n, y, var):
    m = y.shape[1]
    assert m in LOOKS and var.shape == y.shape
    se = np.sqrt(var.mean(axis=1)).clip(min=1e-10)
    cols = [np.full(len(y), float(m == 10)), np.full(len(y), np.log(n)), np.log(se)]
    sse = []
    future = []
    for b in PAIRS[k]:
        r, h, pred = fit(y, b)
        z = r / se[:, None]
        sse.append((z * z).sum(axis=1))
        future.append(pred)
        cols.append(np.arcsinh(h / se))
        cols.extend(np.arcsinh(z).T)
        if m == 9:
            cols.append(np.zeros(len(y)))
    sse = np.column_stack(sse)
    old = np.column_stack(future)[np.arange(len(y)), sse.argmin(1)]
    return np.column_stack(cols), sse.min(axis=1), old


def expand(y):
    # Profile the shape, refitting level and growth for each candidate. Parabolic
    # interpolation gives an exponent between neighbouring grid points.
    v = y - y.mean(axis=1, keepdims=True)
    scores = (v @ basis(y.shape[1])) ** 2
    k = scores.argmax(axis=1)
    j = k.clip(1, len(GRID) - 2)
    left, mid, right = scores[np.arange(len(scores))[:, None], j[:, None] + np.arange(-1, 2)].T
    off = 0.5 * (right - left) / np.maximum(2 * mid - left - right, 1e-20)
    beta = GRID[k] + np.where(k == j, np.clip(off, -0.5, 0.5), 0) * (GRID[1] - GRID[0])
    residual, _, next_value = fit(y, beta)
    return beta, (residual**2).sum(1), next_value


def forward(x, weights):
    mu, scale, w1, b1, w2, b2, w3, b3 = weights
    z = np.clip((x - mu) / scale, -8, 8)
    a = np.maximum(z @ w1 + b1, 0)
    b = np.maximum(a @ w2 + b2, 0)
    return (b @ w3 + b3)[:, 0]


def read_model(path):
    model = json.loads(path.read_text())
    return [np.asarray(w) for w in model["weights"]], model["thresholds"]


def comparison(k, n, y, var, weights):
    # Baselines and a possible repair are evaluated for all alternatives offline.
    # This calculation does not feed the fitted beta to the neural detector.
    x, small, old = pair_info(k, n, y, var)
    logits = forward(x, weights)
    beta, large, new = expand(y)
    se2 = var.mean(1)
    lack = small / (y.shape[1] - 2)
    gain = small - large / se2
    return np.column_stack([logits, lack, gain]), beta, old, new


NAMES = ("network", "lack", "gain")
