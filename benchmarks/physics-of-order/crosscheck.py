"""Independent adaptive orbits, direct second variations and median chord checks."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from physics import cubic, panel, simulate

# isort: split
from audit import direct, same
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from compare import Observer, decide, predict_boundary, same_order

EXAMPLES = [
    ("new", 95, 2, 3),
    ("stress", 5, 2, 2),
    ("stress", 34, 1, 3),
    ("stress", 45, 2, 2),
    ("stress", 62, 1, 3),
]


def adaptive(case):
    tag, i, k, h = case
    grid, rr, n = panel(tag)
    e, M, z0, v0 = grid[i]
    E0 = brentq(lambda E: E - e * np.sin(E) - M, -1.0, 2 * np.pi + 1.0, xtol=1e-15)
    end = 2 * np.pi * simulate.STOPS[h]

    # E is the eccentric anomaly. dt/dE = 1-e cos E.
    def radius(t):
        return 1 - e * np.cos(t + E0)

    t = np.arange(n) * 2 * np.pi / n
    y = np.r_[z0 + rr[k] * np.cos(t), v0 + rr[k] * np.sin(t)]

    def force(t, y):
        u = radius(t)
        z = y[:n]
        return np.r_[y[n:] * u, -u * z / ((u / 2) ** 2 + z * z) ** 1.5]

    def tangent(t, state):
        z, v, a, b, c, d, *hess = state
        u = radius(t)
        w = (u / 2) ** 2 + z * z
        fp = (2 * z * z - (u / 2) ** 2) / w**2.5
        fpp = 3 * z * (3 * (u / 2) ** 2 - 2 * z * z) / w**3.5
        y0, y1, y2, p0, p1, p2 = hess
        return u * np.array(
            [
                v,
                -z / w**1.5,
                c,
                d,
                fp * a,
                fp * b,
                p0,
                p1,
                p2,
                fp * y0 + fpp * a * a,
                fp * y1 + fpp * a * b,
                fp * y2 + fpp * b * b,
            ]
        )

    def final(fn, y):
        res = solve_ivp(
            fn,
            (0, end),
            y,
            t_eval=[end],
            method="DOP853",
            atol=2.0e-15,
            rtol=8.0e-14,
            max_step=0.02,
        )
        assert res.success
        return res.y[:, -1]

    cloud = final(force, y).reshape(2, n).T
    x = final(tangent, [z0, v0, 1.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    a, b, c, d = x[2:6]
    H = x[6:].reshape(2, 3)
    v = np.array([a * H[1] - c * H[0], b * H[1] - d * H[0]])
    alt = np.r_[x[:6], v[0], v[1, -1]]
    return cloud, alt


def chord_check(z):
    n = len(z)
    m = n // 2
    u = np.arange(m)
    y = z[u + m] - z[u]
    w = z[(u[:, None] + np.arange(1, n)) % n] - z[u, None, :]
    A = y[:, 0, None] * w[:, :, 1] - y[:, 1, None] * w[:, :, 0]
    a = np.column_stack([A[:, : m - 1], -A[:, m:]])
    return np.all(a < 0) or np.all(a > 0)


def check():
    observer = Observer()
    with ProcessPoolExecutor(5) as pool:
        outputs = list(pool.map(adaptive, EXAMPLES))
    for case, (other, alt) in zip(EXAMPLES, outputs, strict=True):
        tag, i, k, h = case
        grid, rr, n = panel(tag)
        g = grid[i : i + 1].copy()
        raw = cubic(g, jobs=1)[0, h]
        cloud = simulate.sitnikov(4096, n, 1, g, rr[k : k + 1].copy())[3][0, 0, h]
        typ, (order, phases) = observer.kind(cloud)
        typ2, (cycle, other_phases) = observer.kind(other)
        assert typ == typ2 == 2 and same_order(order, cycle)
        assert np.array_equal(phases, other_phases) and chord_check(other[order])
        hits = direct(order.tolist())
        q, j, axis = predict_boundary(alt, n, 0.0)
        predicted = decide(q, j, n, axis @ (other[j % n] - other[(j + n // 2) % n]))
        assert np.max(abs(cloud - other)) < 1.0e-9
        assert np.linalg.norm(raw[2:6] - alt[2:6]) / np.linalg.norm(raw[2:6]) < 1e-8
        assert np.linalg.norm(raw[6:] - alt[6:]) / np.linalg.norm(raw[6:]) < 1e-8
        print(
            tag,
            i,
            "state max",
            np.max(abs(cloud - other)),
            "rel Jacobian",
            np.linalg.norm(raw[2:6] - alt[2:6]) / np.linalg.norm(raw[2:6]),
            "rel cubic",
            np.linalg.norm(raw[6:] - alt[6:]) / np.linalg.norm(raw[6:]),
            "matches",
            len(hits),
            "same",
            same(hits),
            "proposal",
            predicted,
            "true",
            phases,
        )
        if tag == "stress":
            assert not hits
        else:
            assert predicted == 111 and list(phases) == [110]


def crossings(order):
    n = len(order)
    r = order.argsort()
    d = (r - np.roll(r, 1) + n // 2) % n - n // 2
    assert max(abs(d)) < n // 2
    count = np.zeros(n, dtype=int)
    for i, jump in enumerate(d):
        lo = r[i] - max(jump, 0)
        count[(lo + 1 + np.arange(abs(jump))) % n] += 1
    return count


def resolutions():
    obs = Observer()
    grid, radii, _ = panel("stress")
    for _, i, k, h in EXAMPLES[1:]:
        cloud = simulate.sitnikov(
            4096, 1024, 1, grid[i : i + 1].copy(), radii[k : k + 1].copy(), until=simulate.STOPS[h]
        )[3][0, 0, h]
        outcomes = []
        for size in [128, 256, 512, 1024]:
            typ, info = obs.kind(cloud[:: 1024 // size])
            outcomes.append(typ)
            if size == 256:
                assert typ == 2
                c = info[0]
                count = crossings(c)
                assert set(count) == {2, 4} and (count[:128] + count[128:]).min() == 6
                assert not direct(c.tolist())
        print("Stress", i, "orders at 128 through 1024", outcomes)
        assert outcomes == ([2, 2, 1, 1] if i == 62 else [1, 2, 1, 1])
    grid, radii, _n = panel("old")
    z = simulate.sitnikov(4096, 2048, 1, grid[183:184].copy(), radii[:1].copy(), until=4)[3][
        0, 0, 2
    ]
    outcomes = [obs.kind(z[:: 2048 // size])[0] for size in [128, 256, 512, 1024, 2048]]
    print("Earlier centre 183 at four periods", outcomes)
    assert outcomes == [2, 2, 2, 2, 1]


if __name__ == "__main__":
    check()
    resolutions()
