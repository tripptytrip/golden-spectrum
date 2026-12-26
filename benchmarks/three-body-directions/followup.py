"""Exploratory checks chosen after the first Sitnikov run."""

import numpy as np

from geometry import layers
from simulate import GRID, R, sitnikov


def neighbourhood():
    rng = np.random.default_rng(267184)
    centres = rng.uniform(
        [0.34, np.pi - 0.01, -0.005, 1.245], [0.36, np.pi + 0.01, 0.005, 1.255], (128, 4)
    )
    radii = np.r_[0.02, 0.02 * np.sqrt((0.5 + np.arange(16)) / 16)]
    return centres, radii


def binary_gain(values, yes):
    """Final two axes of values index examples and target coordinates."""
    a = values - values.mean(-2, keepdims=True)
    p = yes.mean()
    d = (a[..., yes, :]).sum(-2) / yes.size
    return (d * d).sum(-1) / ((a * a).sum(-1).mean(-1) * p * (1 - p))


def disc_median():
    # For a unit disc P(|v|<=x) = (2/pi)(asin x + x sqrt(1-x^2)).
    lo, hi = 0.0, 1.0
    for _ in range(60):
        x = (lo + hi) / 2
        if np.arcsin(x) + x * np.sqrt(1 - x * x) < np.pi / 4:
            lo = x
        else:
            hi = x
    return x


def local_scores(c):
    _, rad = neighbourhood()
    output = {}
    n = c.shape[-2]
    s = abs(np.sin(2 * np.pi * (np.arange(n) + 0.5) / n))
    for name, idx, cut in [
        ("ring", slice(1), np.sqrt(0.5)),
        ("disc", slice(1, None), disc_median()),
    ]:
        y = c[:, idx]
        mask = (s * rad[idx, None] > 0.02 * cut).ravel()
        a = y.mean(1)
        # Projection sign is constant along each ray. Average over radii first.
        normal = a.var(1).sum(1) / y.var((1, 2)).sum(1)
        sign = layers(a)[1][:, 0] * normal
        mag = binary_gain(y.reshape(len(y), -1, 2), mask)
        output[name] = {
            "sign": sign,
            "magnitude": mag,
            "wins": int(sum(mag > sign)),
            "mean_gain": float(np.mean(mag - sign)),
            "fraction_yes": mask.mean(),
        }
    return output


def free_cut(y):
    # Intersect a translated half-plane with a circle. Any contiguous arc can occur.
    n = len(y)
    z = y - y.mean(0)
    prefix = np.vstack([np.zeros((1, z.shape[-1])), np.cumsum(np.tile(z, (2, 1)), 0)])
    best = 0.0
    for length in range(1, 1 + n // 2):
        d = prefix[length : length + n] - prefix[:n]
        gain = (d * d).sum(-1) / (length * (n - length) * z.var(0).sum())
        if gain.max() > best:
            best = gain.max()
            loc = int(gain.argmax()), length
    return float(best), loc


def selector(train, test, jac):
    # Calibration directions j/64. Test directions (k+.5)/512.
    assert train.shape[-2] == 64 and test.shape[-2] == 512
    shape = train.shape[:-2]
    dim = train.shape[-1]
    x = train.reshape(-1, 64, dim)
    y = test.reshape(-1, 512, dim)
    # 32 centred directions and 16 magnitude cuts. Physical diameter boundaries
    # are half-way between adjacent calibration headings.
    table = []
    for period in [64, 32]:
        offsets = np.arange(period // 2) - 0.5
        read = lambda t, offsets=offsets, period=period: np.where(
            (t[None, :] - offsets[:, None]) % period < period / 2, 1.0, -1.0
        )
        table.append((read(np.arange(64)), read((np.arange(512) + 0.5) / 8)))
    question = np.vstack([d[0] for d in table])
    held = np.vstack([d[1] for d in table])
    assert (question.sum(1) == 0).all() and (held.sum(1) == 0).all()
    forecast = x.mean(1, keepdims=True)
    denom = np.sum((y - forecast) ** 2, axis=(1, 2)) / 512
    # The training contrast is half the difference of conditional means.
    contrast = (question @ (x - forecast)) / 64
    cross = (held @ (y - forecast)) / 512
    predicted = (contrast**2).sum(2)
    earned = (2 * (contrast * cross).sum(2) - predicted) / denom[:, None]

    def choose(a):
        ties = a >= a.max(1, keepdims=True) - 1.0e-12 * (1.0e-12 + a.max(1, keepdims=True))
        return ties / ties.sum(1, keepdims=True)

    sign = choose(predicted[:, :32])
    both = choose(predicted)
    theta = 2 * np.pi * (np.arange(32) + 15.5) / 64
    direction = np.linalg.svd(jac, full_matrices=False)[2][..., 0, :]
    proj = (direction @ np.stack([np.cos(theta), np.sin(theta)])) ** 2
    tangent = choose(np.broadcast_to(proj[:, None], shape + (32,)).reshape(-1, 32))
    r = {
        "sign": (sign * earned[:, :32]).sum(1),
        "joint": (both * earned).sum(1),
        "tangent": (tangent * earned[:, :32]).sum(1),
        "random": earned[:, :32].mean(1),
        "magnitude": both[:, 32:].sum(1),
        "blind": denom,
    }
    return {k: a.reshape(shape) for k, a in r.items()}


def witness(n=4096, steps=4096):
    # Use midpoint headings to avoid ties at the velocity and magnitude boundaries.
    # All values are required only once, so use a single trajectory batch.
    _, _, _, c = sitnikov(steps, n, 1, GRID[184:185], R[-1:], 0.5, 4)
    return c[0, 0, 2]


def describe_witness(c, all_arcs=True):
    n = len(c)
    a, b, _rewards, _waves = layers(c)
    th = 2 * np.pi * (np.arange(n) + 0.5) / n
    mask = abs(np.sin(th)) > np.sqrt(0.5)
    report = {
        "n": n,
        "means": [c[~mask].mean(0), c[mask].mean(0)],
        "best_sign": b[0],
        "best_magnitude": b[1],
        "odd": a[0],
        "second_band": a[1],
        "velocity_magnitude": binary_gain(c, mask),
        "velocity_sign": binary_gain(c, np.sin(th) > 0),
    }
    if all_arcs:
        report["translated"], report["arc"] = free_cut(c)
    return report
