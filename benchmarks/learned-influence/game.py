"""An offer of two or three hidden readings, a price and a single paid action. No route generator."""

from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


class Adam:
    def __init__(self, weights):
        self.weights = weights
        self.m = [np.zeros_like(w) for w in weights]
        self.v = [np.zeros_like(w) for w in weights]
        self.n = 0

    def update(self, derivs, lr):
        self.n += 1
        for w, m, v, g in zip(self.weights, self.m, self.v, derivs, strict=True):
            m *= 0.9
            m += 0.1 * g
            v *= 0.999
            v += 0.001 * g * g
            w -= lr * (m / (1 - 0.9**self.n)) / (np.sqrt(v / (1 - 0.999**self.n)) + 1e-8)


def replies(size):
    # Two learned sign embeddings averaged over an unordered row can be
    # computed with two frequencies. The two columns are for - and +.
    return np.column_stack((np.arange(size, -1, -1), np.arange(size + 1))) / size


def practice(seed, steps=2048, batch=2048):
    """Fit a blind forecaster to a fresh outcome from the same context."""
    rng = np.random.default_rng(seed)
    w = rng.normal(size=2) * 0.1
    opt = Adam([w])
    for it in range(steps):
        size = 16 if it % 2 == 0 else 64
        k = rng.integers(size + 1, size=batch)
        x = replies(size)[k]
        target = rng.integers(size, size=batch) < k
        # A random guess with win/loss is equivalent to the binary label.
        g = rng.integers(2, size=batch)
        observed = np.where(g == target, g, 1 - g)
        opt.update([x.T @ (x @ w - observed) / batch], 0.025 * (1 - it / steps) + 0.0001)
    return w


def play(rng, k, size, forecaster, mode):
    # Buy before the row is chosen. Buying reveals enough to answer perfectly.
    # Otherwise the forecaster sees only the row and predicts a fresh sign.
    batch = len(k)
    price = rng.random(batch)
    act = rng.integers(2, size=batch)
    positive = k[np.arange(batch), rng.integers(k.shape[1], size=batch)]
    true = rng.integers(size, size=batch) < positive
    p = (replies(size)[positive] @ forecaster).clip(0, 1)
    if mode == "one":
        win = (p >= 0.5) == true
    elif mode == "two":
        guesses = rng.random((batch, 2)) < p[:, None]
        win = (guesses == true[:, None]).any(axis=1)
    else:
        raise ValueError(mode)
    earned = np.where(act == 1, 1 - price, win.astype(float))
    return price, act, earned
