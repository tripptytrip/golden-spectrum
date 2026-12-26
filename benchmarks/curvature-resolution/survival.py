"""Integer consequences of repeated arc extensions, and a separate physical forecast."""

from functools import lru_cache

import numpy as np

from source import physics

# isort: split
from geometry import examine, orientations, seam


def opened(c):
    cut = seam(c.tolist())
    if cut is None:
        return None
    for order in orientations(c.tolist(), cut[0]):
        a = examine(order)
        if a.applies and a.reach == len(c) - 1:
            return np.asarray(order)
    return None


def repeats(c):
    """s[k] chooses the side of label C[k], d[k] records a same-side repeat."""
    n = len(c)
    s = np.zeros(n, dtype=int)
    start = c[0]
    for k in range(1, n - 1):
        if c[k] == (start - 1) % n:
            s[k] = -1
            start = c[k]
        else:
            assert c[k] == (start + k) % n
            s[k] = 1
    d = np.zeros(n, dtype=int)
    d[2:-1] = (s[1:-2] + s[2:-1]) // 2
    return d, 2 * c[0] + np.cumsum(s[:-1])


def last(d):
    """Width reached by the reconstructed alternating question. Zero for no match."""
    at = np.flatnonzero(d)
    n = len(d)
    if not len(at):
        return n // 2
    u = int(at[0])
    if u >= 4 and (u & (u - 1)) == 0 and np.array_equal(at, np.arange(u, n, u)):
        return u // 2
    return 0


@lru_cache(None)
def widths(n):
    return tuple(1 << i for i in range(n.bit_length() - 2))


def by_marks(d):
    n = len(d)
    mask = 0
    for h in widths(n):
        # Each interval contains h pairs of successive extensions.
        if not d[h + 1 : n - h : 2].reshape(-1, h).sum(1).any():
            mask += h
    return mask, last(d)


def shortcut(d):
    n = len(d)
    odd = np.flatnonzero(d[1::2]) * 2 + 1
    if len(odd) and len(set(d[odd])) > 1:
        return None
    limit = max(np.minimum(odd, n - odd), default=0)
    mask = int(not d[::2].any()) + sum(h for h in widths(n) if h > 1 and h > limit)
    return mask, last(d)


@lru_cache(None)
def all_masks(n):
    w = np.repeat([*widths(n), n // 2], [*widths(n), n // 2])
    phase = np.arange(n - 1) - w + 1
    values = ((np.arange(n)[:, None] - phase) % (2 * w) < w).T.copy()
    keys = np.packbits(values ^ values[:, :1], axis=1)
    return values, dict(zip(map(bytes, keys), zip(w, phase, strict=True), strict=True)), w, phase


def brute(c):
    """Independent equality of every reconstructed partition to every original one."""
    masks, lookup, w, phase = all_masks(len(c))
    v = masks[:, np.argsort(c)]
    keys = np.packbits(v ^ v[:, :1], axis=1)
    found = []
    for i, key in enumerate(map(bytes, keys)):
        if key in lookup:
            found.append((int(w[i]), int(phase[i]), *map(int, lookup[key])))
    return found


def verify(c, d, mid, found):
    n = len(c)
    m = n // 2
    mask, v = by_marks(d)
    simple = shortcut(d)
    assert simple is None or simple == (mask, v)
    keep = lambda k: int((mid[k - 1] - k + 1) // 2 % k)
    expected = [(m, 0, m, keep(m))]
    for h in widths(n):
        if mask & h:
            expected.append((2 * h, h, h, keep(h)))
    if v:
        expected.append((1, 0, v, int(min(c[:2]) + 1) % v if abs(c[0] - c[1]) == 1 else 0))
    assert sorted(expected) == sorted(found), (c, d, expected, found)
    return mask, v


def components(raw, r, n):
    """Signed bend K and transverse change B in the fastest input frame."""
    _, _, _, angle, _ = physics.reduce(raw)
    v = np.array([np.cos(angle), np.sin(angle)])
    b = np.array([-v[1], v[0]])
    t = raw[6:][np.indices((2,) * 3).sum(axis=0)]
    K = r * np.einsum("i,j,k,ijk", v, v, v, t)
    B = -r * np.einsum("i,j,k,ijk", v, b, b, t)
    if K > 0:
        K, B, angle = -K, -B, angle + np.pi
    k = np.arange(1, n)
    grid = 2 * np.pi / n
    x = np.cos(np.pi * k / n)
    y = np.cos(np.pi * ((k + n // 2) % n) / n)
    scale = 2 / (K * grid) if K else 0.0
    bend = scale / (x - y)
    bend[n // 2 - 1] = 0.0
    drift = B * x / grid
    return angle / grid, K, B, drift, bend


def probabilities(curve):
    n = len(curve) + 1
    return np.array([max(0.0, 1.0 - np.ptp(curve[h - 1 :: 2 * h])) for h in widths(n)])


def estimate(angle, curve, offset=0.0):
    n = len(curve) + 1
    parity = np.arange(n - 1) % 2
    mid = 2 * np.rint(angle - offset + curve - parity * 0.5).astype(int) + parity
    mask = sum(h for h in widths(n) if np.ptp(mid[h - 1 :: 2 * h]) == 0)
    s = np.diff(mid)
    if np.any(abs(s) != 1):
        return mid, mask, -1
    d = np.zeros(n, dtype=int)
    d[2:-1] = (s[:-1] + s[1:]) // 2
    return mid, mask, last(d)
