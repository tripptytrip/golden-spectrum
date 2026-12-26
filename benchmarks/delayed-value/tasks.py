"""Generate independent, permuted synthetic tasks and their logged pair examples."""

from math import comb

import numpy as np


def amplitude(n, family):
    if family == "route":
        return 1.0
    if family in ("equal", "partial"):
        return 1.0 / (1 + comb(n - 1, 2))
    raise ValueError(family)


def layouts(rng, batch, n, family):
    """Return E[Y | two answers], with axes (layout, button, answer, button, answer).

    Every button independently has a uniform answer among 2(n-1) colours.
    The diagonal is a placeholder. The policy cannot repeat the first reading.
    """
    q = n - 1
    r = 2 * q
    p = np.arange(n)
    root = rng.integers(n, size=batch)
    is_root = root[:, None] == p
    perm = rng.permuted(np.broadcast_to(np.arange(r), (batch, n, r)), axis=2)
    gates, signs = perm // 2, 1 - 2 * (perm % 2)
    # A random order of neighbours is already implicit in the shuffled gate names.
    target = p[None, None, :] - (p[None, None, :] > p[None, :, None])
    allowed = gates[:, :, :, None] == target[:, :, None, :]
    if family == "route":
        # All leaf answers are available to the root, and to no other leaf.
        other = is_root[:, None, None, :]
    elif family == "equal":
        # In a non-root all neighbours use the very same pair of colours.
        other = gates[:, :, :, None] == 0
    elif family == "partial":
        special = rng.integers(q, size=(batch, n, 1))
        other = gates[:, :, :, None] == (target == special)[:, :, None, :]
    else:
        raise ValueError(family)
    open_end = np.where(is_root[:, :, None, None], allowed, other)
    open_end &= (p[:, None] != p)[None, :, None, :]
    local = open_end * signs[:, :, :, None]
    truth = (local[:, :, :, :, None] * local.transpose(0, 3, 1, 2)[:, :, None, :, :]) * amplitude(
        n, family
    )
    return truth, root


def calibrate(rng, truth, depth):
    """Sample depth*r^2 fresh labelled trials per unordered pair.

    Complete off-diagonal tables by transposition, using the same data twice.
    No per-colour stratification. Ties and absent cells both estimate zero.
    """
    batch, n, r, _, _ = truth.shape
    i, j = np.triu_indices(n, k=1)
    sizes = rng.multinomial(
        depth * r * r, np.full(r * r, 1 / (r * r)), size=(batch, len(i))
    ).reshape(batch, len(i), r, r)
    plus = rng.binomial(sizes, (1 + truth[:, i, :, j, :].transpose(1, 0, 2, 3)) / 2)
    means = np.zeros_like(sizes, dtype=float)
    np.divide(2 * plus - sizes, sizes, out=means, where=sizes > 0)
    inputs = np.zeros_like(truth)
    inputs[:, i, :, j, :] = means.transpose(1, 0, 2, 3)
    inputs[:, j, :, i, :] = means.transpose(1, 0, 3, 2)
    return inputs
