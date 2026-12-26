"""Separate DOP853 integration for the prespecified exceptions in plan.md."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from predict import inputs, physics
from report import table
from score_rings import gap, labelled

# isort: split
from compare import Observer, same_order
from survival import opened

EXCEPTIONS = {
    "development": [(186, 0.02, 8), (87, 0.02, 4)],
    "fresh": [(55, 0.02, 2), (41, 0.02, 4), (118, 0.002, 8)],
    "check": [(71, 0.02, 8), (92, 0.02, 8)],
    "challenge": [
        (11, 0.05, 4),
        (36, 0.1, 2),
        (69, 0.05, 4),
        (71, 0.1, 2),
        (75, 0.1, 8),
        (123, 0.02, 8),
        (126, 0.05, 4),
    ],
    "wide": [
        (1, 0.05, 4),
        (12, 0.1, 2),
        (18, 0.05, 4),
        (23, 0.1, 2),
        (33, 0.1, 2),
        (37, 0.1, 1),
        (40, 0.1, 2),
        (42, 0.05, 8),
        (47, 0.1, 1),
        (52, 0.1, 2),
    ],
}


def integrate(key):
    tag, i, r, t = key
    g, _, n, d = inputs(tag)
    e, M, z0, v0 = g[i]
    initial = brentq(lambda E: E - e * np.sin(E) - M, -1.0, 2 * np.pi + 1, xtol=1.0e-15)
    angle = (np.arange(n) + d) * 2 * np.pi / n
    state = np.r_[z0 + r * np.cos(angle), v0 + r * np.sin(angle)]

    def rhs(phase, x):
        a = 1 - e * np.cos(phase + initial)
        z = x[:n]
        return np.r_[x[n:] * a, -a * z / ((a / 2) ** 2 + z**2) ** 1.5]

    end = 2 * t * np.pi
    result = solve_ivp(
        rhs, (0, end), state, method="DOP853", t_eval=[end], rtol=8e-14, atol=2e-15, max_step=0.02
    )
    assert result.success
    return result.y[:, -1].reshape(2, n).T.copy()


def check():
    cases = [(tag, *q) for tag, items in EXCEPTIONS.items() for q in items]
    obs = Observer()
    primary = {}
    for tag, items in EXCEPTIONS.items():
        grid, rr, n, offset = inputs(tag)
        rows = grid[[i for i, r, t in items]]
        ref = physics.simulate.sitnikov(4096, n, 8, rows, rr, shift=offset)[3]
        for j, (i, r, t) in enumerate(items):
            primary[(tag, i, r, t)] = ref[j, list(rr).index(r), physics.simulate.STOPS.index(t)]
    with ProcessPoolExecutor(8) as pool:
        for key, alt in zip(cases, pool.map(integrate, cases), strict=True):
            z = primary[key]
            deviation = np.max(abs(alt - z))
            a, first = obs.kind(z)
            b, second = obs.kind(alt)
            if key[0] in ("check", "challenge"):
                tag, i, r, time = key
                q = table(tag, "halves")
                idx = np.flatnonzero(
                    (q["centre"] == i) & (q["radius"] == r) & (q["periods"] == time)
                ).item()
                phase = int(q["ten_phase"][idx])
                order = (phase + np.arange(len(z))) % len(z)
                value = gap(alt, order)
                discrepancy = abs(gap(z, order) / value - 1)
                assert a == b and discrepancy < 1e-4 and q["ten"][idx] / value > 1.01
                print(
                    key,
                    "screen error factor",
                    q["ten"][idx] / value,
                    "coordinate",
                    deviation,
                    "relative change",
                    discrepancy,
                    flush=True,
                )
                continue
            assert a == b == 2 and same_order(first[0], second[0])
            c = opened(first[0])
            u, m = labelled(z, {}, c)
            v, q = labelled(alt, {}, c)
            errors = [abs(u["margin"] / v["margin"] - 1)]
            for x, y in zip(m, q, strict=True):
                if x["margin"]:
                    errors.append(abs(x["margin"] / y["margin"] - 1))
            print(
                key,
                "coordinate",
                deviation,
                "half relative",
                errors[0],
                "max relative",
                max(errors),
                flush=True,
            )
            assert deviation < 1e-7 and max(errors) < 1.0e-3


if __name__ == "__main__":
    check()
