"""Cross-check all first-half horizon labels using an independent adaptive solver."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.integrate import solve_ivp

T = 6.32591398
DEADLINES = T * np.array([0.25, 0.5, 1.0, 2.0])
PAIRS = list(combinations(range(3), 2))
START = np.array(
    [
        0.97000436,
        -0.24308753,
        -0.97000436,
        0.24308753,
        0.0,
        0.0,
        0.466203685,
        0.43236573,
        0.466203685,
        0.43236573,
        -0.93240737,
        -0.86473146,
    ]
)
OPTIONS = {"method": "DOP853", "rtol": 2e-12, "atol": 2e-14, "max_step": T / 128}


def rhs(t, state):
    xy = state[:6].reshape(3, 2)
    delta = np.roll(xy, -1, axis=0) - xy
    f = delta / (delta**2).sum(axis=1)[:, None] ** 1.5
    return np.concatenate((state[6:], (f - np.roll(f, 1, axis=0)).ravel()))


def separation2(s):
    return min(
        (s[2 * i] - s[2 * j]) ** 2 + (s[2 * i + 1] - s[2 * j + 1]) ** 2 for i, j in PAIRS
    )


def safe_stop(t, s):
    return separation2(s) - 0.55**2


safe_stop.terminal = True
safe_stop.direction = -1


def minimum(i, j):
    def turn(t, x):
        return (x[2 * i] - x[2 * j]) * (x[6 + 2 * i] - x[6 + 2 * j]) + (
            x[2 * i + 1] - x[2 * j + 1]
        ) * (x[7 + 2 * i] - x[7 + 2 * j])

    turn.direction = 1
    return turn


EVENTS = [safe_stop] + [minimum(i, j) for i, j in PAIRS]


def one(state):
    # An earlier .55 crossing suffices. Otherwise inspect each local
    # minimum of pair distance before the deadline and the deadline itself.
    sol = solve_ivp(rhs, [0.0, 2 * T], state, events=EVENTS, dense_output=True, **OPTIONS)
    assert sol.success
    near = [
        t
        for ts, states in zip(sol.t_events, sol.y_events, strict=True)
        for t, x in zip(ts, states)
        if separation2(x) <= 0.60**2
    ]
    first = min(near, default=np.inf)
    return [first <= t or separation2(sol.sol(t)) <= 0.60**2 for t in DEADLINES]


def cases():
    sample = T * np.arange(24) / 48
    states = solve_ivp(rhs, [0.0, T], START, t_eval=sample, **OPTIONS)
    assert states.success
    basis = np.array([[-1, 1, 0], [-1, -1, 2]]) / np.sqrt([[2], [6]])
    for s in states.y.T:
        x, y = s[2:4] - s[:2]
        frame = np.array([[x, y], [-y, x]]) / np.hypot(x, y)
        for offset in product([-0.06, -0.02, 0.02, 0.06], repeat=4):
            z = s.copy()
            z[6:] += (basis.T @ np.reshape(offset, (2, 2)) @ frame).ravel()
            assert np.linalg.norm(z[6:].reshape(3, 2).sum(0)) < 1e-11
            yield z


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    start = perf_counter()
    ticks = np.loadtxt(
        Path(__file__).parent / "data/ticks.csv", dtype=int, delimiter=","
    ).ravel()
    expected = (ticks[:, None] > 0) & (ticks[:, None] <= [3072, 6144, 12288, 24576])
    with ProcessPoolExecutor(args.jobs) as pool:
        observed = np.array(list(pool.map(one, cases(), chunksize=12)))
    print(
        "DOP853 checks",
        observed.size,
        "disagreements",
        (expected != observed).sum(),
        "seconds",
        round(perf_counter() - start, 1),
    )
    np.testing.assert_array_equal(expected, observed)
