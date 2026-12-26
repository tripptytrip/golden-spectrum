"""A shared neural scorer for the two choices. No task generator import."""

import numpy as np


def init(rng):
    w = rng.normal(size=(5, 8))
    w[1] *= 0.05
    w[2:] *= 0.3
    return w


def softmax(x):
    p = np.exp(x - x.max(axis=-1, keepdims=True))
    return p / p.sum(axis=-1, keepdims=True)


def masked(x):
    n = x.shape[1]
    return np.where(np.eye(n, dtype=bool)[None, :, None, :], -np.inf, x)


def hidden(z, weights):
    return np.maximum(0, z[..., None] * weights[0] + weights[1]).mean(axis=-2)


def scores(h, weights):
    continuation, attention, second = (h @ weights[2:].T).transpose(4, 0, 1, 2, 3)
    attention = softmax(masked(attention))
    first = (attention * continuation).sum(axis=-1).mean(axis=-1)
    return first, masked(second), attention, continuation


def draw(rng, p):
    r = rng.random((len(p), 1))
    return (r > np.cumsum(p, axis=1)[:, :-1]).sum(axis=1)


def action(rng, h, weights):
    """Draw one trajectory per example from both stochastic policies."""
    first, second, _, _ = scores(h, weights)
    batch, n, r, _ = second.shape
    idx = np.arange(batch)
    i = draw(rng, softmax(first))
    a = rng.integers(r, size=batch)
    j = draw(rng, softmax(second[idx, i, a]))
    b = rng.integers(r, size=batch)
    return idx, i, a, j, b


def gradient(z, h, weights, path, credit):
    """Gradient ascent on the two log probabilities, with terminal credit."""
    idx, i, a, j, _ = path
    first, second, alpha, continuation = scores(h, weights)
    batch, n, r, _ = alpha.shape
    df = -softmax(first)
    df[idx, i] += 1
    df *= credit[:, None] / batch
    dc = df[:, :, None, None] * alpha / r
    da = dc * (continuation - (continuation * alpha).sum(axis=-1, keepdims=True))
    ds = np.zeros_like(alpha)
    ds[idx, i, a] = -softmax(second[idx, i, a])
    ds[idx, i, a, j] += 1
    ds *= credit[:, None, None, None] / batch
    dproj = np.stack((dc, da, ds), axis=-1)
    dweights = np.zeros_like(weights)
    dweights[2:] = dproj.reshape(-1, 3).T @ h.reshape(-1, 8)
    dh = dproj @ weights[2:]
    dm = z[..., None] * weights[0] + weights[1] > 0
    dweights[0] = np.einsum("...i,...i->i", dh, (dm * z[..., None]).mean(axis=-2), optimize=True)
    dweights[1] = np.einsum("...i,...i->i", dh, dm.mean(axis=-2), optimize=True)
    return dweights
