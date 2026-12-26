"""Reintegrate in physical time with RK45 and a separately coded force difference."""

import argparse
import itertools
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.integrate import solve_ivp

from predict import Flight, read


def check(item):
    p, q = item
    e, z, v, n = [p[k] for k in ("e", "z", "v", "n")]
    s = np.sin(np.pi / n)
    r = s * s
    h = r * s
    delta = s**2.5
    # Direct states on the largest rings. Use log1p and expm1 for smaller gaps.
    direct = n == 256
    labels = np.array([1.0, -1.0, 1.0, -1.0])
    vel = v + np.array([1, 1, -1, -1]) * r * np.cos(np.pi / n)
    pert = np.zeros((4, 2))
    pert[:, 0] = labels
    central = np.column_stack((np.full(4, z), vel))
    if direct:
        pert = central + h * pert
    state = np.r_[0.0, central.flatten(), pert.flatten()]
    flight = Flight(e, z, v)
    times = np.linspace(p["E"], 2 * np.pi, 17)
    breaks = np.unique(np.r_[0.0, p["switch"], flight.clock(times), flight.clock(flight.crossings)])

    def rhs(t, y, amp):
        rate = 1 - e * np.cos(y[0])
        R2 = rate * rate / 4
        a = y[1:9].reshape(4, 2)
        b = y[9:].reshape(4, 2)
        out = np.empty_like(y)
        out[0] = 1 / rate
        out[1::2] = y[2::2]
        x = a[:, 0]
        y2 = b[:, 0]
        sq = x * x + R2
        out[2:9:2] = -x * sq ** (-1.5)
        if direct:
            out[10::2] = -y2 * (R2 + y2 * y2) ** (-1.5) * (1 + delta * amp)
        else:
            # The perturbed inverse-cube multiplier equals the nominal
            # multiplier times (1 + corr).
            corr = np.expm1(-1.5 * np.log1p(h * y2 * (2 * x + h * y2) / sq))
            out[10::2] = -(sq ** (-1.5)) * (
                x * corr / h + y2 * (1 + corr) + (x + h * y2) * (1 + corr) * amp * (delta / h)
            )
        return out

    for t0, t1 in itertools.pairwise(breaks):
        mid = (t0 + t1) / 2
        direction = (
            -1
            if mid < p["switch"]
            else 1
            if mid < p["time"]
            else p["u" + str(np.searchsorted(flight.clock(times), mid) - 1)]
        )
        force_sign = -np.sign(flight.start[1] or v) * (-1) ** np.sum(
            (flight.crossings > 1e-10) & (flight.clock(flight.crossings) < mid)
        )
        ans = solve_ivp(
            rhs,
            (t0, t1),
            state,
            args=(labels * direction * force_sign,),
            method="RK45",
            rtol=2.0e-12,
            atol=2.0e-14,
            max_step=0.0125,
            t_eval=[t1],
        )
        assert ans.success
        state = ans.y[:, -1]
        if t1 == breaks[-1] or abs(t1 - p["time"]) < 1.0e-13:
            zpair = state[9:].reshape(4, 2)
            if direct:
                zpair = (zpair - state[1:9].reshape(4, 2)) / h
            ratios = np.linalg.norm(zpair[::2] - zpair[1::2], axis=1) * 2
            if t1 == breaks[-1]:
                terminal = max(ratios)
            else:
                first = ratios
                worst = np.min(labels * (zpair @ [p["wz"], p["wv"]])) * 4
    errors = abs(
        np.array([*first, worst, terminal]) - [q["upper"], q["lower"], q["worst"], q["terminal"]]
    )
    assert max(errors) < 0.0001, (p["index"], n, p["factor"], errors)
    if p["factor"] == 0.98:
        assert worst > 1
    if p["factor"] == 1.02:
        assert max(*first, terminal) < 1
    return direct, errors


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--jobs", type=int, default=8)
    jobs = cli.parse_args().jobs
    if not __debug__ or jobs < 1:
        cli.error("Use a positive worker count and enable assertions.")
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        result = list(
            pool.map(
                check,
                [
                    (p, q)
                    for p, q in zip(read("plans.csv"), read("scores.csv"), strict=True)
                    if p["ok"]
                ],
            )
        )
    for direct in (True, False):
        data = [x for d, x in result if d == direct]
        print(
            len(data),
            "direct" if direct else "scaled",
            "comparisons, largest errors",
            np.max(data, axis=0),
        )
