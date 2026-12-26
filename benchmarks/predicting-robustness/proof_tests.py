"""Check the ideal parabolic formula and compare two hull algorithms."""

import numpy as np

from physical import check_direction
from predict import margin, parabola

# isort: split
from margins import half_margin


def test():
    # Parallel segments and two collapsed hulls.
    for xs, expected in [([0, 1, 3, 4], 1), ([1, 4, 2, 3], 0), ([1, 1, 2, 2], 0.5)]:
        points = np.column_stack((xs, np.zeros(4)))
        assert margin(points, [0, 1], [2, 3])[0] == expected
    total = 0
    rng = np.random.default_rng(26001241)
    errors = []
    for n in (8, 16, 32, 64, 128, 256, 512):
        m = n // 2
        for f in (0.02, 0.13, 0.44, 0.67, 0.95):
            d = f * np.pi / n
            x = np.cos(2 * np.pi * np.arange(n) / n + d)
            order = x.argsort()[::-1]
            for c in (0.01, 0.5, 2.0, 100.0):
                z = np.column_stack([x, c * x * x])
                values = []
                for k in range(m):
                    a, b = np.split(np.roll(order, -k), 2)
                    val, axis = margin(z, a, b)
                    calc = parabola(1, c, d, n, min(k, m - k)) if k else np.sin(d)
                    errors.append(abs(calc / val - 1))
                    assert abs(check_direction(z, a, b, axis) - val) < 1e-12
                    values.append(val)
                    total += 1
                for h in (1 << j for j in range(n.bit_length() - 2)):
                    assert np.isclose(values[h], min(values[h : m : 2 * h]), atol=2.0e-12)
    print("Parabolic checks", total, "maximum relative error", max(errors))
    assert max(errors) < 1e-6
    for n in (8, 16, 64, 128):
        for j in range(100):
            z = rng.normal(size=(n, 2))
            if j % 2:
                idx = np.argsort(z[:, 0])
            else:
                idx = rng.permutation(n)
            x, y = np.split(idx, 2)
            v, w = margin(z, x, y)
            assert abs(check_direction(z, x, y, w) - v) < 1.0e-12
            _, axis = half_margin(z, idx)
            independent = check_direction(z, x, y, axis)
            assert abs(v - independent) < 1.0e-10
    print("400 independent hull comparisons passed")


if __name__ == "__main__":
    test()
