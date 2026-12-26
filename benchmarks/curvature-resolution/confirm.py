"""Reintegrate the surprising cancellation with an independent solver."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np

from source import physics

# isort: split
from compare import Observer, same_order
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from fronts import reconstruct
from survival import brute, opened, repeats, verify


def independent(grid, r, n):
    e, M, z0, v0 = grid
    initial = brentq(lambda E: E - e * np.sin(E) - M, -1.0, 2 * np.pi + 1, xtol=1.0e-15)
    t = np.arange(n) * 2 * np.pi / n
    state = np.r_[z0 + r * np.cos(t), v0 + r * np.sin(t)]

    def rhs(phase, x):
        a = 1 - e * np.cos(phase + initial)
        z = x[:n]
        return np.r_[x[n:] * a, -a * z / ((a / 2) ** 2 + z**2) ** 1.5]

    end = 16 * np.pi
    result = solve_ivp(
        rhs, (0, end), state, method="DOP853", t_eval=[end], rtol=8e-14, atol=2e-15, max_step=0.02
    )
    assert result.success
    return result.y[:, -1].reshape(2, n).T


def check():
    grid = physics.sample(26001231, 80)[58:59].copy()
    r = 0.02
    primary = physics.simulate.sitnikov(4096, 4096, 1, grid, np.array([r]))[3][0, 0, 3]
    raw = physics.cubic(grid, jobs=1)[0, 3]
    fast = physics.reduce(raw)[3]
    alt = independent(grid[0], r, 4096)
    error = np.max(abs(alt - primary))
    print("maximum absolute coordinate change", error)
    assert error < 1.0e-8
    reader = Observer()
    for n in (256, 512):
        for s in range(8):
            a = primary[s * (512 // n) :: 4096 // n]
            b = alt[s * (512 // n) :: 4096 // n]
            state, info = reader.kind(b)
            assert state == 2
            order = opened(info[0])
            assert order is not None
            result = reconstruct(a, fast, s / 8)
            assert result is not None and same_order(result[0], order)
            d, mid = repeats(order)
            found = brute(order)
            mask, _ = verify(order, d, mid, found)
            assert mask & (n // 4)
            print(n, s, "signed sum", d[n // 4 + 1 : 3 * n // 4 : 2].sum(), "matches", len(found))


if __name__ == "__main__":
    check()
