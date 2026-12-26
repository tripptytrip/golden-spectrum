"""Independent adaptive integration in eccentric anomaly, plus direct score tests."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from followup import describe_witness, selector, witness
from geometry import layers, reconstruct, statistics
from simulate import GRID, STOPS, figure, sitnikov


def run_group(args):
    mode, first, last = args
    if mode == "centre":
        e, phase, z, v = GRID[first:last].T
        initial = np.array([z, v, *np.broadcast_to(np.eye(2).reshape(4, 1), (4, len(v)))])
        times = 2 * np.pi * np.array(STOPS)
    else:
        angle = 2 * np.pi * (np.arange(first, last) + 0.5) / 4096
        e = 0.35
        phase = np.pi
        initial = np.array([0.02 * np.cos(angle), 1.25 + 0.02 * np.sin(angle)])
        times = [8 * np.pi]

    # At periapsis or apoapsis E0 = M0. Integrate from E0 to E0 + 2*pi*k.
    def rhs(s, state):
        w = 1 - e * np.cos(s + phase)
        z, v, *rest = state.reshape(initial.shape)
        u = z * z + (w / 2) ** 2
        a = -w * z / u**1.5
        out = [w * v, a]
        if rest:
            k = w * (2 * z * z - (w / 2) ** 2) / u**2.5
            b, c, d, f = rest
            out.extend([w * d, w * f, k * b, k * c])
        return np.stack(out).ravel()

    sol = solve_ivp(
        rhs,
        (0.0, times[-1]),
        initial.ravel(),
        method="DOP853",
        max_step=0.032,
        t_eval=times,
        rtol=4e-13,
        atol=5e-15,
    )
    assert sol.success
    return sol.y.reshape(*initial.shape, len(times)).transpose(1, 2, 0)


def adaptive(jobs=8):
    with ProcessPoolExecutor(jobs) as pool:
        y = np.vstack(list(pool.map(run_group, [("centre", i, i + 12) for i in range(0, 192, 12)])))
        c = np.vstack(
            list(pool.map(run_group, [("ring", i, i + 128) for i in range(0, 4096, 128)]))
        )[:, 0]
    z, j, _, _ = sitnikov(4096, 4, jobs, radii=np.array([0.02]))
    dz = abs(y[:, :, :2] - z)
    dj = y[:, :, 2:].reshape(-1, 4, 2, 2) - j
    per = np.linalg.norm(dj, axis=(-2, -1)) / np.linalg.norm(j, axis=(-2, -1))
    w = witness()
    d = abs(c - w)
    print("Max state error by period", dz.max((0, 2)))
    print("Max relative tangent difference", per.max(0))
    print("Maximum witness difference", d.max(), describe_witness(c))
    assert d.max() < 2.0e-6 and dz.max() < 1.0e-5 and per.max() < 1.0e-4


def direct():
    rng = np.random.default_rng(8001)
    for n in (8, 32, 256, 512):
        u = 2 * np.pi * np.arange(n) / n
        x = np.stack([np.cos(u), np.sin(u)], 1)
        jac = rng.normal(size=(10, 3, 6, 2))
        linear = (x @ jac.swapaxes(-2, -1))[:, None]
        r = statistics(jac, linear)
        np.testing.assert_allclose(r["fast"][:, 0], r["linear"], atol=1.0e-12)
        np.testing.assert_allclose(r["best"], r["fast"], atol=1.0e-12)
        y = rng.normal(size=(3, n, 2))
        band, _best, rewards, raw = layers(y)
        np.testing.assert_allclose(reconstruct(raw), y - y.mean(-2, keepdims=True), atol=1.0e-11)
        den = y.var(1).sum(1)
        for k, group in enumerate(rewards):
            step = n // (1 << k)
            for b in range(step // 2):
                t = (np.arange(n) - b) % step < step // 2
                loss = 0.5 * (y[:, t].var(1).sum(1) + y[:, ~t].var(1).sum(1))
                np.testing.assert_allclose(group[:, b], 1 - loss / den, atol=1e-12)
            spectrum = np.fft.fft(y, axis=1) / n
            line = (abs(spectrum[:, 1 << k :: 2 << k]) ** 2).sum((1, 2)) / den
            np.testing.assert_allclose(line, band[:, k], atol=1e-12)
    z, j, _, c = figure(1536, 4, radii=np.array([1.0e-5]))
    path = np.loadtxt(
        Path(__file__).resolve().parents[1] / "three-body/data/reference.csv", delimiter=","
    )
    sample = (np.arange(24)[:, None] * 8 + np.array([96, 192, 384])) % 384
    np.testing.assert_allclose(z, path[sample], atol=3.0e-7, rtol=0)
    fd = ((c[:, 0, :, :2] - c[:, 0, :, 2:]) / 2.0e-5).swapaxes(-1, -2)
    np.testing.assert_allclose(j, fd, atol=2.0e-5, rtol=1.0e-5)
    # Refit conditional means and apply each selected question directly, using
    # actual measured coordinates on the circle instead of block indices.
    sample = witness(4096)
    train, test = sample[::64], sample[4::8]

    def pose(t):
        return np.stack((np.cos(t), np.sin(t)), 1)

    known = pose(2 * np.pi * np.arange(64) / 64)
    extra = pose(2 * np.pi * (np.arange(512) + 0.5) / 512)
    candidate = np.arange(32)
    planes = pose(2 * np.pi * (candidate + 15.5) / 64)
    folds = pose(2 * np.pi * (candidate[:16] + 7.5) / 64)

    def explicit(coords):
        return np.column_stack([coords @ planes.T > 0, abs(coords @ folds.T) > np.sqrt(0.5)])

    train_bits, test_bits = explicit(known), explicit(extra)
    a = selector(train[None, None, None], test[None, None, None], np.eye(2)[None, None])
    trial, held = [], []

    def error(x, y):
        return np.mean(np.sum((x - y) ** 2, axis=1))

    for flag, other in zip(train_bits.T, test_bits.T, strict=True):
        forecasts = np.stack([train[~flag].mean(0), train[flag].mean(0)])
        trial.append(error(train, forecasts[flag.astype(int)]))
        held.append(1 - error(test, forecasts[other.astype(int)]) / error(test, train.mean(0)))
    for name, number in [("sign", 32), ("joint", 48)]:
        np.testing.assert_allclose(a[name].item(), held[np.argmin(trial[:number])], atol=1e-11)
    print(
        "Checked linear examples, direct conditional losses, Fourier bands and figure-eight derivatives."
    )


if __name__ == "__main__":
    direct()
    adaptive()
