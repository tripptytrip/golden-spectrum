"""Post-fit checks in rational arithmetic. The deployment gate never sees the wiring."""

from fractions import Fraction as F

import numpy as np


def rational(values, edges, groups):
    # Compute the exact pooled model that uses the learned discrete types.
    n = len(groups) // 2
    t = int(values[0])
    sole = int(values[2 : 2 + 2 * n].sum())
    upper = np.triu_indices(2 * n, 1)
    exceptional = edges[upper]
    same = groups[upper[0]] == groups[upper[1]]
    raw = values[2 + 2 * n :]

    def mean(ix):
        return F(int(raw[ix].sum()), 2 * t * int(ix.sum()))

    if not (edges.sum(1) == 1).all() or (exceptional & same).any():
        return None
    mu = F(sole, 2 * n * t) - F(1, 6 * n)
    tau = mean(exceptional)
    s = mean(~exceptional & same)
    c = mean(~exceptional & ~same)
    return (2 * mu, s + c, s - c, 2 * (tau - c))


def gate(values, edges, groups):
    coeffs = rational(values, edges, groups)
    if coeffs is None:
        return False
    a, b, c, e = coeffs
    return b >= 0 and e > abs(a) + b + abs(c)


def certified(values, edges, groups, wiring, q):
    # Offline only. Compare a learned model with the environment's ground truth.
    n = len(wiring) // 2
    if not gate(values, edges, groups):
        return False
    if not edges[wiring[:n], wiring[n:]].all():
        return False
    if not (groups[wiring[:n]] == groups[wiring[0]]).all():
        return False
    _, _, c, _ = rational(values, edges, groups)
    return (c > 0 and q == 3) or (c < 0 and q == 1) or (c == 0 and q == 2)
