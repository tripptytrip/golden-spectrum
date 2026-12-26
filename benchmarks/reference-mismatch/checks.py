"""Independent implementations for finite linear optimisation and selected trajectories."""

import itertools
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from pooled import make
from wider import (
    DATA,
    DELTA,
    METHODS,
    TESTS,
    boundaries,
    challenge,
    clear,
    decode,
    m,
    method,
    panel,
    penalty,
    read_rows,
    signs,
)


def linear():
    rng = np.random.default_rng(26001249)
    count = 0
    # Enumerate all vertices at every time. Include exact ties and repeated rows.
    for k in (1, 2, 3, 4):
        for D in (0, 0.00016, 0.001, 0.00195, 0.002):
            a = DELTA
            vertices = [(a, a), (-a, -a), (a, a - D), (a - D, a), (-a, -a + D), (-a + D, -a)]
            pairs = np.array(list(itertools.product(vertices, repeat=k)))
            for _ in range(8):
                n = 8
                K = rng.normal(size=(n, k))
                K[0] = 0.0
                K[1] = K[2]
                y = rng.normal(size=n)
                start = int(rng.integers(n // 2))
                yes, no = m.split(n, start)
                label = signs(n, start)
                l, h = boundaries(y, K, start, D)
                for r in range(n):
                    all_changes = pairs[:, :, 0] @ K.T - (pairs[:, :, 1] @ K[r])[:, None]
                    common, extra = penalty(K, r)
                    pen = DELTA * common + D * extra
                    assert max(abs(all_changes.max(axis=0) - pen)) < 1e-14
                    target = (y - y[r]) + all_changes
                    assert abs(target[:, no].max() - l[r]) < 1e-13
                    assert abs(target[:, yes].min() - h[r]) < 1e-13
                    for j in range(n):
                        x, t, f = challenge(label, K, j, r)

                        # Rebuild just the k decisions to check the attaining endpoint.
                        def bits(code, k=k):
                            return 2 * ((code >> np.arange(k)) & 1) - 1

                        C = (DELTA - D * 0.5) * bits(x)
                        u = C + 0.5 * D * bits(t)
                        v = C + 0.5 * D * bits(f)
                        assert abs(-label[j] * (u @ K[j] - v @ K[r]) - pen[j]) < 1e-14
                        count += 1
    print(count, "target/reference support comparisons with vertex enumeration", flush=True)


def cases():
    for tag in ("standard", "wide"):
        plans, scores, pool = (
            read_rows(DATA / f"{tag}-{x}.csv") for x in ("plans", "scores", "pooled")
        )
        good = [j for j, p in enumerate(plans) if p["policy"] == 1]
        for group, results in enumerate((scores, pool)):
            for test in TESTS:
                col = test + "_margin"
                selected = set(sorted(good, key=lambda j: abs(results[j][col]))[:2])
                for j in good:
                    passed = results[j][col] > 0
                    if (
                        (test in METHODS and (plans[j][test + "_min"] > 0) != passed)
                        or (test in ("half", "shared") and not passed)
                        or (test == "beyond" and passed)
                    ):
                        selected.add(j)
                for j in sorted(selected):
                    p = plans[j]
                    pair = (
                        make(p, results[j][test + "_code"]) if group else np.array(decode(p, test))
                    )
                    yield tag, j, test, p, pair, results[j][col]


def integrate(case):
    tag, j, test, p, pair, expected = case
    grid, _, n, offset = panel(tag)
    e, M, z, v = grid[p["centre"]]

    def eccentric(m):
        return brentq(lambda x: x - e * np.sin(x) - m, m - 1, m + 1, xtol=1e-15)

    initial_angles = (np.arange(n) + offset) * 2 * np.pi / n
    ref = p[method(test) + "_ref"]
    theta = np.r_[initial_angles, initial_angles[ref]]
    x = np.r_[z + p["radius"] * np.cos(theta), v + p["radius"] * np.sin(theta)]
    times = [eccentric(M + k * np.pi / 2) for k in range(pair.shape[1] + 1)]
    for k, (a, b) in enumerate(itertools.pairwise(times)):
        eta = np.full(n + 1, pair[0, k])
        eta[-1] = pair[1, k]

        def field(t, y, eta=eta):
            u, w = y.reshape(2, n + 1)
            speed = 1 - e * np.cos(t)
            return speed * np.r_[w, -u * (1 + eta) / ((0.5 * speed) ** 2 + u * u) ** 1.5]

        result = solve_ivp(
            field, (a, b), x, t_eval=[b], rtol=8e-14, atol=2e-15, method="DOP853", max_step=0.025
        )
        assert result.success
        x = result.y[:, -1]
    ends = x.reshape(2, n + 1).T
    z = ends[:-1]
    h = z.copy()
    h[ref] = ends[-1]
    measured = min(clear(p, test, z, h))
    err = abs(measured - expected)
    assert (measured > 0) == (expected > 0) and err < 0.001, (tag, j, test, measured, expected)
    return err


if __name__ == "__main__":
    linear()
    work = list(cases())
    unique = {}
    for tag, j, test, p, pair, expected in work:
        key = tag, j, method(test), tuple(pair.ravel())
        unique[key] = (tag, j, test, p, pair, expected)
    print(len(work), "selected comparisons,", len(unique), "distinct integrations", flush=True)
    with ProcessPoolExecutor(max_workers=8) as pool:
        errors = list(pool.map(integrate, unique.values()))
    print("Maximum absolute change in normalised clearance", max(errors))
