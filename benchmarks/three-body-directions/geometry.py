"""Optimal directional sign, tangent prediction and odd-part ceiling."""

import numpy as np


def statistics(jac, cloud):
    # Index order centre, radius, deadline, heading, forecast component.
    n = cloud.shape[-2]
    m = n // 2
    assert n >= 8 and n % 4 == 0
    centered = cloud - cloud.mean(-2, keepdims=True)
    total = np.sum(centered**2, axis=(-2, -1)) / n
    assert np.all(total > 0)
    # On moving the cut one step, a pair of antipodal headings swaps signs.
    odd = (centered[..., :m, :] - centered[..., m:, :]) * 0.5
    start = odd.mean(-2, keepdims=True)
    shift = np.cumsum(odd[..., :-1, :], axis=-2) * (-2 / m)
    mean = np.concatenate([start, start + shift], -2)
    values = (mean**2).sum(-1) / total[..., None]
    peak = values.max(-1)
    cap = (odd**2).sum(axis=(-2, -1)) / m / total

    th = np.arange(n) * (2 * np.pi / n)
    unit = np.stack((np.cos(th), np.sin(th)), 1)
    first = centered.swapaxes(-1, -2) @ unit * (2 / n)
    energy = (first**2).sum((-1, -2)) * 0.5 / total
    _, singular, vt = np.linalg.svd(jac, full_matrices=False)
    # The positive side for cut k is headings k..k+m-1.
    angle = np.arctan2(vt[..., 0, 1], vt[..., 0, 0]) % np.pi
    cut = (angle * (n / (2 * np.pi)) - (m - 1) * 0.5) % m
    closest = (np.floor(cut + 0.5).astype(int)) % m
    take = lambda k: np.take_along_axis(values, k[:, None, :, None], axis=-1)[..., 0]
    fast = take(closest)
    # When an antipodal pair lies on the diameter average the two neighbouring cuts.
    on_edge = abs((cut % 1) - 0.5) < 1e-9
    if on_edge.any():
        base = np.floor(cut).astype(int)
        fast = np.where(on_edge[:, None, :], 0.5 * (take(base) + take((base + 1) % m)), fast)
    # Linear optima on the finite angular grid.
    s = singular[..., 0] ** 2
    d = singular[..., 1] ** 2
    delta = (cut - np.round(cut)) * (2 * np.pi / n)
    linear = (
        8
        / (n * np.sin(np.pi / n)) ** 2
        * (s * np.cos(delta) ** 2 + d * np.sin(delta) ** 2)
        / (s + d)
    )
    assert np.all(peak <= cap + 1e-11) and np.all(cap <= 1 + 1e-11)
    assert np.all(energy <= cap + 1e-11)
    return {
        "sigma": singular[..., 0],
        "small": singular[..., 1],
        "angle": angle,
        "linear": linear,
        "total": total,
        "best": peak,
        "fast": fast,
        "regret": peak - fast,
        "random": values.mean(-1),
        "odd": cap,
        "fundamental": energy,
        "axis": values.argmax(-1),
        "scores": values,
    }


def layers(y):
    """Dyadic square waves and their orthogonal component energies."""
    n = y.shape[-2]
    if n < 2 or n & (n - 1):
        raise ValueError("Expected a power of two headings")
    a = y - y.mean(-2, keepdims=True)
    total = (a * a).sum(-1).mean(-1)
    energy = []
    rewards = []
    waves = []
    while a.shape[-2] > 1:
        m = a.shape[-2] // 2
        diff = (a[..., :m, :] - a[..., m:, :]) * 0.5
        energy.append((diff**2).sum(-1).mean(-1) / total)
        d0 = diff.mean(-2, keepdims=True)
        move = -2 / m * np.cumsum(diff[..., :-1, :], axis=-2)
        d = np.concatenate((d0, d0 + move), -2)
        waves.append(d)
        rewards.append((d * d).sum(-1) / total[..., None])
        a = (a[..., :m, :] + a[..., m:, :]) * 0.5
    band = np.stack(energy, -1)
    best = np.stack([s.max(-1) for s in rewards], -1)
    assert np.max(abs(band.sum(-1) - 1)) < 1.0e-10 and np.all(best <= band + 1e-10)
    return band, best, rewards, waves


def reconstruct(waves):
    """Invert all collected signed conditional mean contrasts."""
    a = np.zeros_like(waves[-1])
    for w in waves[::-1]:
        m = w.shape[-2]
        next_w = np.concatenate([w[..., 1:, :], -w[..., :1, :]], axis=-2)
        diff = m * 0.5 * (w - next_w)
        a = np.concatenate([a + diff, a - diff], axis=-2)
    return a
