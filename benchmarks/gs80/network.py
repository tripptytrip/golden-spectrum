"""Numpy inference. The only data entry point is an observed two-setting view."""

import json
import math

import numpy as np


def features(view, mode="readings"):
    """Three candidate rows. The first two positions have measurements. Position 3 does not."""
    if view is None or len(view["model"]) != 2:
        return None
    n = view["n"]
    y = np.asarray(view["y"])
    se = np.asarray(view["se"])
    assert y.shape == se.shape == (2,)
    x = np.log(np.asarray(view["order"]) / 32)
    models = view["model"]
    mu = np.array([p["mu"] for p in models])
    cov = np.array([p["cov"] for p in models])
    sd = np.sqrt(np.maximum(np.diagonal(cov, axis1=1, axis2=2), 1e-12))
    rho = np.clip(cov / sd[:, :, None] / sd[:, None, :], -0.999999, 0.999999)
    z = (y[None, :] - mu[:, :2]) / sd[:, :2]
    gap = (mu[0] - mu[1]) / np.hypot(sd[0], sd[1])
    common = [
        math.log(n),
        np.arcsinh(models[1]["bic"] - models[0]["bic"]),
        *x[:2],
        *np.arcsinh(gap[:2]),
    ]
    if mode == "readings":
        common += [
            *np.arcsinh(z.ravel()),
            *np.arcsinh(abs(z.ravel())),
            *np.log(np.maximum(se, 1e-10)),
        ]
    elif mode == "bits":
        common += list((abs(z.ravel()) <= 2.576).astype(float))
    elif mode != "blind":
        raise ValueError(mode)
    for i in range(2):
        common += [*np.log(sd[i, :2]), np.arctanh(rho[i, 0, 1])]
    rows = []
    for j in range(2, 5):
        extra = [x[j], np.arcsinh(gap[j])]
        for i in range(2):
            extra += [np.log(sd[i, j]), *np.arctanh(rho[i, j, :2])]
        rows.append(common + extra)
    result = np.array(rows, dtype=float)
    if not np.isfinite(result).all():
        raise ArithmeticError("Nonfinite feature")
    return result


def softmax(z):
    h = np.exp(z - z.max(axis=-1, keepdims=True))
    return h / h.sum(axis=-1, keepdims=True)


def layers(x, w):
    a = np.maximum(0, x @ w[0] + w[1])
    b = np.maximum(0, a @ w[2] + w[3])
    return a, b, softmax(b @ w[4] + w[5])


def predict(x, weights):
    # Probabilities of neither correct, improved, lost, both correct.
    mu, scale, *w = weights
    return layers(np.clip((x - mu) / scale, -6, 6), w)[2]


def decode(saved):
    return [np.array(w) for w in saved["weights"]]


def scores(view, mode, weights):
    x = features(view, mode)
    if x is None:
        return None
    p = predict(x, weights)
    return (p[:, 1] - p[:, 2]) / view["n"]


def select(gain, threshold, planner_only=False):
    if gain is None:
        return 1
    index = 0 if planner_only else int(np.argmax(gain))
    return (index + 1) if gain[index] > threshold else 0


class Policy:
    def __init__(self, path, mode="readings"):
        self.mode = mode
        m = json.loads(path.read_text())[mode]
        self.threshold = m["threshold"]
        self.weights = decode(m)

    def __call__(self, view):
        if view is None:
            return None
        return select(scores(view, self.mode, self.weights), self.threshold)
