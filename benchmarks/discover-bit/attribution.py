"""Retrospective controls. Train square neurons from random weights, without a regression fit."""

import json

import numpy as np
from scipy.optimize import minimize

from certify import decode
from evaluate import challenge, save, verify
from net import RIDGE, calibrate, pack, rounded, score, sensor, unpack
from world import DATA, T, calibration, cases, training


def random_start(x, z, y, signed=0):
    signs = np.repeat([1.0, -1.0], signed) if signed else np.ones(2)
    width = len(signs)
    # Contracting with empirical second moments is equivalent to differentiating
    # mean squared error over all rows. No spectral initialisation or target bit.
    m = x.shape[1]
    i, j = np.triu_indices(m)
    scale = z.std()
    cols = np.column_stack((z / scale, x[:, i] * x[:, j] * np.where(i == j, 1.0, np.sqrt(2.0))))
    centre = cols.mean(0)
    X = cols - centre
    C = X.T @ X / len(x) + RIDGE * np.eye(len(centre))
    v = X.T @ (y - y.mean()) / len(x)

    def fun(params):
        W = params[1:].reshape(width, m)
        beta = np.r_[params[0], pack((W.T * signs) @ W)]
        g = C @ beta - v
        return beta @ (g - v), np.r_[
            2 * g[0], (4 * (W * signs[:, None]) @ unpack(g[1:], m)).ravel()
        ]

    for seed in range(26001266, 26001282):
        start = np.r_[0.5, np.random.default_rng(seed).normal(size=width * m) / np.sqrt(m)]
        result = minimize(
            fun,
            start,
            jac=True,
            method="L-BFGS-B",
            options={"maxiter": 2400, "ftol": 1e-13, "gtol": 1e-9, "maxcor": 24, "maxls": 64},
        )
        W = result.x[1:].reshape(width, m)
        b = np.mean(y - z * result.x[0] / scale - (((x @ W.T) ** 2) * signs).sum(1))
        yield (
            str(seed),
            sensor(
                (W.T * signs) @ W, b, coefficient=float(result.x[0] / scale), weights=W.tolist()
            ),
            result.nit,
            bool(result.success),
        )


def spectral(x, z, y):
    m = json.loads((DATA / "models.json").read_text())["quadratic"]
    eig, V = np.linalg.eigh(m["matrix"])
    W = np.sqrt(eig[-2:])[:, None] * V[:, -2:].T
    b = np.mean(y - m["coefficient"] * z - ((x @ W.T) ** 2).sum(1))
    return "spectral", sensor(W.T @ W, b), 0, True


def compress(model, inputs):
    x, z, y = inputs
    eig, V = np.linalg.eigh(model["matrix"])
    W = np.sqrt(np.maximum(eig[-2:], 0.0))[:, None] * V[:, -2:].T
    b = np.mean(y - model["coefficient"] * z - ((x @ W.T) ** 2).sum(1))
    return rounded(sensor(W.T @ W, b))


def main(signed=0):
    verify()
    inputs = training()
    examples = calibration()
    tests = []
    for n, seed, edge in [(8192, 26001258, False), (4096, 26001259, True)]:
        x, e, p = cases(n, seed, edge=edge)
        z, y, *_ = challenge(e, p, T, 5e-9)
        tests.append((x, z, y))
    records = []
    fitted = list(random_start(*inputs, signed=signed))
    if not signed:
        fitted.insert(0, spectral(*inputs))
    for seed, m, nit, converged in fitted:
        simple = compress(m, inputs) if signed else rounded(m)
        try:
            decode(simple)
        except AssertionError:
            same = False
        else:
            same = True
        row = {"start": seed, "iterations": nit, "converged": converged, "same": same}
        for key, model in [("raw", m), ("rounded", simple)]:
            calibrate(model, *examples)
            for (x, z, y), name in zip(tests, ["uniform", "limit"]):
                b = (score(x, model) >= 0).astype(int)
                gap = y * (z - np.asarray(model["thresholds"])[b])
                row[key + "_" + name] = int((gap <= 0).sum())
        records.append(row)
    save("attribution" + (str(signed) if signed else ""), records)
    print(
        signed,
        *[
            sum(a[k] for a in records)
            for k in [
                "converged",
                "same",
                "raw_uniform",
                "raw_limit",
                "rounded_uniform",
                "rounded_limit",
            ]
        ],
        flush=True,
    )


if __name__ == "__main__":
    for width in [0, 2, 4, 16]:
        main(width)
