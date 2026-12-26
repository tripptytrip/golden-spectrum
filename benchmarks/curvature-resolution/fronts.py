"""Recover a proposed full arc order from a labelled physical image.

The proposed phase is from the tangent. Only the candidate check at the end
uses all median chords. There is no call to the earlier reader here.
"""

import numpy as np


def turn(a, b, c):
    """Oriented double area."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def across(a, b, rows):
    return (b[0] - a[0]) * (rows[:, 1] - a[1]) - (b[1] - a[1]) * (rows[:, 0] - a[0])


def seeds(z, s):
    """Find a directed common separating tangent with one outer endpoint."""
    n = len(z)
    m = n // 2
    arc = (s + np.arange(m)) % n
    other = (arc + m) % n
    for p in (other[0], other[-1]):
        rays = z[arc] - z[p]
        direction = rays.mean(0)
        angle = np.arctan2(direction[0] * rays[:, 1] - direction[1] * rays[:, 0], rays @ direction)
        a = arc[angle.argmin()]
        if np.all(across(z[p], z[a], z[arc[arc != a]]) > 0) and np.all(
            across(z[p], z[a], z[other[other != p]]) < 0
        ):
            yield int(a), int(p)


def grow(z, s, a, p):
    """Choose both ends of each successive median chord from at most four points."""
    n = len(z)
    m = n // 2
    lo = hi = (a - s) % n
    left, right = (-1, m - 1) if p == (s - 1) % n else (0, m)
    points = list(map(tuple, z))
    first = [a]
    second = [p]
    for _ in range(1, m):
        x = []
        if lo > 0:
            x.append(lo - 1)
        if hi < m - 1:
            x.append(hi + 1)
        y = [left - 1]
        if (right + 2 - left) % n:
            y.append(right + 1)
        chosen = None
        for i in x:
            for j in y:
                u, v = points[(s + i) % n], points[(s + j) % n]
                if len(x) > 1 and turn(u, points[(s + x[0] + x[1] - i) % n], v) <= 0:
                    continue
                if len(y) > 1 and turn(v, points[(s + y[0] + y[1] - j) % n], u) <= 0:
                    continue
                if chosen is not None:
                    return None
                chosen = i, j
        if chosen is None:
            return None
        i, j = chosen
        lo, hi = min(lo, i), max(hi, i)
        left, right = min(left, j), max(right, j)
        first.append((s + i) % n)
        second.append((s + j) % n)
    return np.array(first + second)


def chords(z, order):
    """Strict positive orientation at every median chord. Return its noise margin."""
    n = len(z)
    m = n // 2
    p = z[order]
    i = np.arange(m)
    u = p[:m, None]
    edge = (p[m:] - p[:m])[:, None]
    j = (i[:, None] + np.r_[1:m, m + 1 : n]) % n
    delta = p[j] - u
    area = delta[:, :, 0] * edge[:, :, 1] - delta[:, :, 1] * edge[:, :, 0]
    area[:, m - 1 :] *= -1
    if area.min() <= 0:
        return None
    third = delta - edge
    side = np.maximum(
        np.einsum("ijk,ijk->ij", edge, edge),
        np.maximum(np.einsum("ijk,ijk->ij", delta, delta), np.einsum("ijk,ijk->ij", third, third)),
    )
    limit = area / (2 * np.sqrt(side))
    a, b = np.unravel_index(limit.argmin(), limit.shape)
    return float(limit[a, b]), order[[a, a + m, j[a, b]]]


def reconstruct(z, fast, offset=0.0):
    """Return an oriented order and its certificate or abstain."""
    n = len(z)
    m = n // 2
    start = int(np.ceil((fast - np.pi / 2) * n / (2 * np.pi) - offset)) % m
    for step in (0, -1, 1):
        for branch in (0, m):
            s = (start + step + branch) % n
            for a, p in seeds(z, s):
                order = grow(z, s, a, p)
                if order is not None:
                    check = chords(z, order)
                    if check is not None:
                        return order, step, check
    return None
