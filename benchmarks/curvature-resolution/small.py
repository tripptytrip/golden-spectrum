"""Checks independent of the gravitational integration."""

from itertools import product

import numpy as np

from fronts import chords
from margins import disturb
from survival import brute, last, repeats, verify

# isort: split
from geometry import examine


def run():
    for n in (8, 16):
        count = alternate = 0
        for bits in product((-1, 1), repeat=n - 2):
            lo = hi = 0
            c = [0]
            for val in bits:
                if val < 0:
                    lo -= 1
                    c.append(lo % n)
                else:
                    hi += 1
                    c.append(hi)
            c.append(hi + 1)
            a = examine(c)
            order = np.array(c)
            d, mid = repeats(order)
            matches = brute(order)
            # Last-layer test even if the short-jump hypotheses fail.
            reached = [v for w, b, v, q in matches if w == 1 and v != 1]
            assert reached == ([last(d)] if last(d) else []), (c, reached, last(d))
            alternate += 1
            if a.applies:
                verify(order, d, mid, matches)
                count += 1
        print(n, "arc orders checked", alternate, "under earlier hypotheses", count)
    # Independent worst-case threshold check on strictly convex polygons.
    rng = np.random.default_rng(26001236)
    for n in (8, 16, 32, 64):
        t = np.arange(n) * 2 * np.pi / n
        for _ in range(10):
            x = t + rng.uniform(-1, 1, n) / n
            z = np.stack([np.cos(x), np.sin(x)], axis=1) @ np.array([[1.0, 0.2], [0.3, 0.9]])
            order = np.arange(n)
            radius, tri = chords(z, order)
            for factor in (0.99, 1.01):
                w = disturb(z, tri, factor)
                assert np.isclose(np.linalg.norm(w - z, axis=1).max(), radius * factor)
                assert (chords(w, order) is None) == (factor > 1)
    print("40 polygon noise checks passed")


if __name__ == "__main__":
    run()
