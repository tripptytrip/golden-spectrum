"""Worst-case per-row movement in the Euclidean height and velocity plane."""

import numpy as np

from fronts import turn


def hull(z):
    ordered = sorted(map(tuple, z))

    def chain(pts):
        h = []
        for p in pts:
            while len(h) >= 2 and turn(h[-2], h[-1], p) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]

    return np.array(chain(ordered) + chain(ordered[::-1]))


def closest(vertices, polygon):
    edges = np.roll(polygon, -1, axis=0) - polygon
    diff = vertices[:, None] - polygon[None]
    scale = (edges**2).sum(1)
    raw = np.einsum("ijk,jk->ij", diff, edges) / scale
    offset = diff - np.clip(raw, 0.0, 1.0)[:, :, None] * edges
    d2 = np.einsum("ijk,ijk->ij", offset, offset)
    i, j = np.unravel_index(d2.argmin(), d2.shape)
    return float(np.sqrt(d2[i, j])), offset[i, j]


def half_margin(z, order):
    """Requires a known strictly separable split. Return radius and a supporting direction."""
    a, b = map(hull, np.split(z[order], 2))
    d, u = closest(a, b)
    e, v = closest(b, a)
    if e < d:
        d, u = e, -v
    axis = u / d
    return d / 2, axis


def sparse(z, budget):
    """Trigonometric interpolation from every N/budget-th state."""
    n = len(z)
    assert n % budget == 0 and budget % 2 == 0
    coef = np.fft.rfft(z[:: n // budget], axis=0) / budget
    coef[-1] *= 0.5
    return np.fft.irfft(coef, n, axis=0) * n


def disturb(z, tri, factor):
    """Move only the three limiting points across the nearest collinearity."""
    trial = z.copy()
    p = z[tri]
    lengths = ((np.roll(p, -1, axis=0) - p) ** 2).sum(1)
    i = int(np.argmax(lengths))
    j, k = (i + 1) % 3, (i + 2) % 3
    u = p[j] - p[i]
    normal = np.array([-u[1], u[0]]) / np.linalg.norm(u)
    shift = normal * ((p[k] - p[i]) @ normal) * 0.5 * factor
    trial[tri[[i, j]]] += shift
    trial[tri[k]] -= shift
    return trial
