"""A direct map from partial observations to action scores. NumPy only."""

import numpy as np


def features(x):
    return (x[:, :, None] == np.arange(4)).reshape(len(x), -1).astype(np.float32)


def init(rng, n, width=96):
    params = []
    for a, b in ((4 * n, width), (width, width), (width, n + 1)):
        w = rng.standard_normal((a, b), dtype=np.float32) * np.float32(np.sqrt(2 / a))
        if b == n + 1:
            w *= 0.3
        params.extend((w, np.zeros(b, dtype="f")))
    return params


def forward(x, p):
    h = np.maximum(0, x @ p[0] + p[1])
    y = np.maximum(0, h @ p[2] + p[3])
    return y @ p[4] + p[5], (x, h, y)


def gradient(d, s, p):
    x, h, y = s
    u = (d @ p[4].T) * (y > 0)
    v = (u @ p[2].T) * (h > 0)
    return [x.T @ v, v.sum(0), h.T @ u, u.sum(0), y.T @ d, d.sum(0)]


class Adam:
    def __init__(self, params):
        self.p = params
        self.m = [np.zeros_like(x) for x in params]
        self.v = [np.zeros_like(x) for x in params]
        self.t = 0

    def step(self, grad, lr):
        self.t += 1
        for p, m, v, g in zip(self.p, self.m, self.v, grad, strict=True):
            m *= 0.9
            m += 0.1 * g
            v *= 0.999
            v += 0.001 * g * g
            p -= lr / (1 - 0.9**self.t) * m / (np.sqrt(v / (1 - 0.999**self.t)) + 1.0e-8)


def run(params, x):
    """Test interface. Only the requested colour is copied into the input."""
    n = x.shape[1]
    answers = np.full_like(x, 4)
    history = np.full_like(x, -1)
    guess = np.zeros(len(x), dtype=np.int8)
    for t in range(n + 1):
        idx = np.where(guess == 0)[0]
        if not len(idx):
            break
        z = answers[idx]
        y, _ = forward(features(z), params)
        y[:, 1:][z != 4] = -np.inf
        who = np.argmax(np.column_stack([abs(y[:, 0]), y[:, 1:]]), axis=1) - 1
        stop = who < 0
        guess[idx[stop]] = np.where(y[stop, 0] >= 0, 1, -1)
        if not stop.all():
            row = idx[~stop]
            j = who[~stop]
            answers[row, j] = x[row, j]
            history[row, t] = j
    return guess, history
