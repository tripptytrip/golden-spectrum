"""Nonlinear challenge pairs relative to nominal starts on the same arc."""

import argparse
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.integrate import solve_ivp

from predict import END, NOISE, Flight, read, record

LABEL = np.array([1.0, -1.0, 1.0, -1.0])
ARC = np.array([1.0, 1.0, -1.0, -1.0])


def pulses(f, p):
    t = p["E"]
    edges = np.unique(np.r_[0.0, p["X"], np.linspace(t, END, 17), f.crossings])
    mid = (edges[1:] + edges[:-1]) / 2
    amps = np.array([-1.0, 1.0, *[p[f"u{j}"] for j in range(16)]])
    ids = np.searchsorted(np.r_[p["X"], np.linspace(t, END, 17)], mid)
    control = -np.sign(f.state(mid)[0]) * amps[ids]
    assert max(abs(control)) <= 1.0
    return edges, control


def score(f, p):
    n = p["n"]
    s = np.sin(np.pi / n)
    r = s**2
    h = r * s
    e, z, v = f.start
    edges, ctrl = pulses(f, p)
    w = np.array([p["wz"], p["wv"]])
    # Integrate y = (actual - nominal arc centre) / h. The acceleration
    # difference uses a rationalised divided difference to avoid subtraction.
    y = np.array([[z] * 4, v + ARC * r * np.cos(np.pi / n), LABEL, np.zeros(4)]).ravel()
    data = {"index": p["index"], "n": n, "factor": p["factor"], "ok": 1}
    for a, b, q in zip(edges[:-1], edges[1:], ctrl, strict=True):

        def rhs(E, Y, q=q):
            x, V, d, u = Y.reshape(4, 4)
            Z = x + h * d
            rate = 1 - e * np.cos(E)
            radius2 = (0.5 * rate) ** 2
            m, l = np.sqrt(radius2 + x * x), np.sqrt(radius2 + Z * Z)
            slope = (-1 + x * (Z + x) * (l * l + l * m + m * m) / ((l + m) * m**3)) / l**3
            force = slope * d - LABEL * q * Z / (l**3 * np.sqrt(s))
            return (rate * np.array([V, -x / m**3, u, force])).ravel()

        ans = solve_ivp(
            rhs, (a, b), y, method="DOP853", max_step=0.045, atol=5e-14, rtol=2e-12, t_eval=[b]
        )
        assert ans.success
        y = ans.y[:, -1]
        if b == p["E"] or b == END:
            arc, states = y.reshape(2, 2, 4)
            half = (states[:, ::2] - states[:, 1::2]) / 2
            ratios = np.linalg.norm(half, axis=0) / NOISE
            if b == p["E"]:
                data.update(
                    upper=ratios[0],
                    lower=ratios[1],
                    worst=min(LABEL * (w @ states)) / NOISE,
                    predicted=p["distance"] / NOISE,
                )
            else:
                J, _ = f.jp(END)
                arc_w = np.linalg.inv(J)[1]
                recover = ARC * (arc_w @ (arc + h * states - f.state(END)[:2, None])) / r
                data.update(
                    terminal=max(ratios), arc_slack=min(recover) - NOISE * s * np.linalg.norm(arc_w)
                )
    return data


def run(plans):
    f = Flight(*[plans[0][k] for k in ("e", "z", "v")])
    return [score(f, p) if p["ok"] else {k: p[k] for k in ("index", "n", "ok")} for p in plans]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--jobs", type=int, default=8)
    args = cli.parse_args()
    if not __debug__ or args.jobs < 1:
        cli.error("Enable assertions and use a positive worker count.")
    plans = read("plans.csv")
    groups = [[p for p in plans if p["index"] == j] for j in sorted({p["index"] for p in plans})]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        rows = [x for part in pool.map(run, groups) for x in part]
    record("scores.csv", rows, args.write)
