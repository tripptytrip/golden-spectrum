"""Learn a second-order value function. All coordinates are anonymous buttons."""

import numpy as np


def unpack(values):
    # t, paid readings, sole counts for each button, twice the symmetric suppression.
    size = len(values) - 2
    k = int((np.sqrt(8 * size + 1) - 1) / 2)
    assert k * (k + 1) // 2 == size
    upper = np.triu_indices(k, 1)
    h = np.zeros((k, k), float)
    h[upper] = values[2 + k :] / 2
    # Use trial-count units throughout. The cost per reading is 2/(3k).
    return values[2 : k + 2] - float(values[0]) / (3 * k), h + h.T


def fit(values):
    """Fit the raw interactions and pool them using a sparse plus one-factor prior."""
    linear, h = unpack(values)
    k = len(linear)
    ids = np.arange(k)
    off = ~np.eye(k, dtype=bool)
    # Learn exceptional edges without specifying which, or how many, are exceptional.
    winner = np.where(off, h, -np.inf).argmax(axis=1)
    mutual = (winner[:, None] == ids[None, :]) & (winner[None, :] == ids[:, None])
    generic = off & ~mutual
    pooled = np.full(k, linear.mean())
    base = np.zeros_like(h)
    if mutual.any():
        base[mutual] = h[mutual].mean()
    base[generic] = h[generic].mean()
    # Best signed rank-one approximation to the residual in squared error.
    lam, u = np.linalg.eigh(h - base)
    index = np.argmax(abs(lam))
    axis = u[:, index]
    if axis[0] < 0:
        axis = -axis
    groups = axis >= 0
    same = groups[:, None] == groups[None, :]
    learned = base.copy()
    for which in (same, ~same):
        selected = generic & which
        if selected.any():
            learned[selected] = h[selected].mean()
    models = {"raw": (linear, h), "sparse": (pooled, base), "pooled": (pooled, learned)}
    return models, mutual, groups, float(lam[index])


def gains(linear, h, z):
    # Net score is constant + linear @ z - z @ h @ z / 2.
    one = -2 * z * (linear - h @ z)
    two = one[:, None] + one[None, :] - 4 * h * z[:, None] * z[None, :]
    return one, two


def climb(model, start, allow_pairs=True):
    """Greedy updates. Prefer single changes on exact ties, then numerical button order."""
    linear, h = model
    z = start.astype(float).copy()
    upper = np.triu_indices(len(z), 1)
    moves = []
    for _ in range(4 * len(z)):
        one, two = gains(linear, h, z)
        options = np.concatenate((one, two[upper])) if allow_pairs else one
        best = options.max()
        if best <= 1e-7:
            return z.astype(int), moves
        index = int(np.flatnonzero(options >= best - 1e-7)[0])
        flip = [index] if index < len(z) else [int(x[index - len(z)]) for x in upper]
        moves.append((flip, float(options[index])))
        z[flip] *= -1
    raise RuntimeError("Unexpectedly long ascent")
