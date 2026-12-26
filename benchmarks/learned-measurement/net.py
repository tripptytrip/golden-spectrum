"""Two neural scorers. All input transformations are defined here."""

import numpy as np


def init(rng, dims):
    layers = []
    for i, j in zip(dims[:-1], dims[1:], strict=True):
        layers.extend([rng.normal(0, np.sqrt(2 / i), size=(i, j)), np.zeros(j)])
    return layers


def dense(w, x):
    history = []
    for weight, bias in zip(w[0::2], w[1::2], strict=True):
        history.append(x)
        x = x @ weight + bias
        if len(history) < len(w) // 2:
            x = np.maximum(x, 0.0)
    return x, history


def back(w, cache, dy):
    gradients = [None] * len(w)
    for i in reversed(range(len(cache))):
        gradients[2 * i] = cache[i].T @ dy
        gradients[2 * i + 1] = dy.sum(0)
        if i:
            dy = (dy @ w[2 * i].T) * (cache[i] > 0)
        else:
            dy = dy @ w[0].T
    return gradients, dy


def coordinates(w, rows, dy=False):
    x = np.asarray(rows, dtype=float) / 256.0
    z, cache = dense(w, x)
    if dy is False:
        return z[:, 0]
    return back(w, cache, dy[:, None])[0]


def anonymous(w, history, dy=False):
    count, k, _ = history.shape
    scale = np.sqrt((history**2).mean(axis=1, keepdims=True)).clip(min=1e-10)
    x = (history / scale).reshape(-1, 2)
    emb, a = dense(w[:4], x)
    pooled = emb.reshape(count, k, -1).mean(axis=1)
    z, b = dense(w[4:], pooled)
    if dy is False:
        return z[:, 0]
    tail, dpool = back(w[4:], b, dy[:, None])
    head, _ = back(w[:4], a, np.repeat(dpool / k, k, axis=0))
    return [*head, *tail]


def probs(z):
    return 1 / (1 + np.exp(-np.clip(z, -80, 80)))


def loss(z, y):
    return float((np.logaddexp(0, z) - y * z).mean())


def read_weights(entry):
    return [np.asarray(matrix) for matrix in entry["weights"]]


def pick(logits):
    return np.abs(logits).argmax(axis=-1)
