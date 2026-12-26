"""Closed-form shear thresholds versus exhaustive median chord inequalities."""

import numpy as np

from compare import Observer, same_order
from physics import limits


def triangle_limits(t):
    n = len(t)
    m = n // 2
    p = np.argsort(np.cos(t))

    def factors(c):
        a = t[c[:m], None]
        b = t[c[m:], None]
        z = np.abs(np.sin((a + b) / 2) * np.sin((t + a) / 2) * np.sin((t + b) / 2))
        z[np.arange(m), c[:m]] = np.nan
        z[np.arange(m), c[m:]] = np.nan
        return z

    return 1 / np.nanmax(factors(np.arange(n))), 1 / np.nanmin(factors(p))


def test():
    obs = Observer()
    count = 0
    for n in (8, 16, 32, 64, 128, 256, 512):
        for f in (0.037, 0.128, 0.312, 0.499, 0.54, 0.777, 0.905, 0.973):
            for sign in [1.0, -1.0]:
                a = np.pi * f / n * sign
                t = np.arange(n) * 2 * np.pi / n - a
                lo, hi = limits(a, n)
                np.testing.assert_allclose([lo, hi], triangle_limits(t), rtol=5e-10, atol=0.0)
                x, y = np.cos(t), np.sin(t)
                for factor in (1 - 1.0e-5, 1 + 1.0e-5):

                    def kind(bend, x=x, y=y):
                        return obs.kind(
                            np.column_stack([x, (y + bend * 0.5 * x * x) / max(1.0, bend * 0.5)])
                        )

                    assert (kind(lo * factor)[0] == 0) == (factor < 1)
                    k, info = kind(hi * factor)
                    hit = k == 2 and same_order(info[0], x.argsort())
                    assert hit == (factor > 1)
                count += 1
    print(count, "grid orientations. Direct triangle thresholds and all four reader checks agree.")
    # A different complete order between the two thresholds.
    t = (2 * np.arange(16) - 0.905) * np.pi / 16
    x = np.cos(t)
    kind, info = obs.kind(np.column_stack([x, np.sin(t) + 8 * x * x]))
    assert kind == 2 and not same_order(info[0], x.argsort())
    print("Intermediate order", info[0])


if __name__ == "__main__":
    test()
