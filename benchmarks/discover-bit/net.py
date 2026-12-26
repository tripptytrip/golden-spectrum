"""Fit a one-bit sensor from a matrix x, measured scalars z and binary decisions y.

No physical variables, group labels or simulator imports enter this module.
"""

import numpy as np
from scipy.optimize import minimize

RIDGE = 1.0e-8


def pack(A):
    i, j = np.triu_indices(len(A))
    return A[i, j] * np.where(i == j, 1.0, np.sqrt(2.0))


def unpack(v, m):
    i, j = np.triu_indices(m)
    A = np.zeros((m, m))
    A[i, j] = A[j, i] = v / np.where(i == j, 1.0, np.sqrt(2.0))
    return A


def sensor(A, bias, w=None, **extra):
    return dict(
        matrix=A.tolist(),
        bias=float(bias),
        linear=(np.zeros(len(A)) if w is None else w).tolist(),
        **extra,
    )


def score(x, model):
    return (
        np.einsum("bi,ij,bj->b", x, np.array(model["matrix"]), x)
        + x @ np.array(model["linear"])
        + model["bias"]
    )


def rounded(model):
    A = np.array(model["matrix"])
    unit = np.max(np.abs(A))
    return sensor(np.rint(A / unit), np.rint(model["bias"] / unit), unit=float(unit))


def fit(x, z, y, ranks=(1, 2), affine=True):
    """Learn quadratic factors by full-batch L-BFGS from the joint covariance."""
    n, m = x.shape
    scale = z.std()
    i, j = np.triu_indices(m)
    features = np.column_stack([z / scale, x[:, i] * x[:, j] * np.where(i == j, 1.0, np.sqrt(2.0))])
    mean = features.mean(0)
    features -= mean
    C = features.T @ features / n + RIDGE * np.eye(len(mean))
    rhs = features.T @ (y - y.mean()) / n
    dense = np.linalg.solve(C, rhs)
    L = np.linalg.cholesky(C)
    minimum = float(y.var() - dense @ rhs)
    A = unpack(dense[1:], m)
    models = {"quadratic": sensor(A, y.mean() - mean @ dense, coefficient=float(dense[0] / scale))}
    if affine:
        X = np.column_stack((z / scale, x, np.ones(n)))
        sol = np.linalg.lstsq(X, y, rcond=None)[0]
        models["affine"] = sensor(A * 0, sol[-1], sol[1:-1], coefficient=float(sol[0] / scale))
    eig, V = np.linalg.eigh(A)

    def objective(theta):
        W = theta[1:].reshape(-1, m)
        pars = np.r_[theta[0], pack(W.T @ W)]
        # Complete the square before optimization to avoid cancelling large terms.
        residual = (pars - dense) @ L
        gradient = L @ residual
        cost = residual @ residual
        G = unpack(gradient[1:], m)
        grad = np.r_[2 * gradient[0], (4 * W @ G).ravel()]
        return cost, grad

    for rank in ranks:
        W = np.sqrt(np.maximum(eig[-rank:], 0))[:, None] * V[:, -rank:].T
        init = np.r_[dense[0], W.ravel()]
        opt = minimize(
            objective,
            init,
            method="L-BFGS-B",
            jac=True,
            options={"maxiter": 2400, "ftol": 1e-14, "gtol": 1e-9, "maxcor": 24, "maxls": 64},
        )
        W = opt.x[1:].reshape(-1, m)
        A = W.T @ W
        pars = np.r_[opt.x[0], pack(A)]
        models[f"rank{rank}"] = sensor(
            A,
            y.mean() - mean @ pars,
            coefficient=float(opt.x[0] / scale),
            weights=W.tolist(),
            iterations=int(opt.nit),
            converged=bool(opt.success),
            initial_loss=float(minimum + objective(init)[0]),
            loss=float(minimum + opt.fun),
        )
    if 2 in ranks:
        models["compact"] = rounded(models["rank2"])
    return models


def calibrate(model, x, z):
    bits = score(x, model) >= 0
    thresholds = []
    sizes = []
    gaps = []
    for bit in [False, True]:
        use = bits == bit
        sizes.append(int(sum(use)))
        if not np.any(use):
            use = ~use
        low = z[0, use].min()
        high = z[1, use].max()
        thresholds.append(round(float((low + high) / 2), 10))
        gaps.append(float((low - high) / 2))
    model.update(thresholds=thresholds, sizes=sizes, half_gaps=gaps)
    return model
