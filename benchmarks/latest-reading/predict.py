"""Fit a short-time projection from one nominal flight, without observing the target."""

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, least_squares

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
END = 2 * np.pi
NOISE = 0.25
EXAMPLES = ((0.0, 0.09, 0.71), (0.2, 0.13, 1.05), (0.33, -0.16, 1.38), (0.2, 0.0, 1.05))
SEED = 26001250


def cases():
    rng = np.random.default_rng(SEED)
    fresh = rng.uniform([0.0, 0.06, 0.5], [0.35, 0.28, 1.45], size=(16, 3))
    fresh[8:, 1] = 0
    return [*EXAMPLES, *map(tuple, fresh)]


def anomaly(e, t):
    return brentq(lambda E: E - e * np.sin(E) - t, t - 1, t + 1, xtol=1e-15)


def force(e, E, z):
    scale = 1 - e * np.cos(E)
    D = (scale / 2) ** 2 + z**2
    return scale, -z / D**1.5, (3 * z * z / D - 1) / D**1.5


def short(e, z, v, n):
    m = 0 if z else 1
    c = abs(force(e, 0.0, z)[1]) if z else abs(v) / ((1 - e) / 2) ** 3
    b = 2 ** (-1 / (1 + m))
    rho = (np.sqrt(np.sin(np.pi / n)) / c) ** (1 / (m + 2))
    C = (1 - b) / (m + 2)
    return rho * ((1 - NOISE) / C) ** (1 / (m + 2)), b, rho


def unit(x):
    return x / np.linalg.norm(x)


class Flight:
    """J and the primitive of J^{-1} e2 |F| in eccentric anomaly."""

    def __init__(self, e, z, v):
        self.start = (e, z, v)
        self.e = e

        def rhs(E, y):
            z, v, a, b, c, d, _, _ = y
            speed, f, g = force(e, E, z)
            return speed * np.array([v, f, c, d, g * a, g * b, -b * abs(f), a * abs(f)])

        def edge(E, y):
            return y[0]

        ans = solve_ivp(
            rhs,
            (0.0, END),
            [z, v, 1.0, 0.0, 0.0, 1.0, 0.0, 0.0],
            method="DOP853",
            dense_output=True,
            events=edge,
            rtol=5e-14,
            atol=1e-15,
            max_step=0.015,
        )
        assert ans.success
        self.state = ans.sol
        self.crossings = ans.t_events[0]
        assert abs(np.linalg.det(self.jp(END)[0]) - 1) < 1e-7

    def clock(self, E):
        return E - self.e * np.sin(E)

    def jp(self, E):
        y = self.state(E)
        return y[2:6].reshape(2, 2), y[6:]

    def calculation(self, n, T, S):
        J, P = self.jp(T)
        B, Q = self.jp(S)
        k = J @ np.array([-B[0, 1], B[0, 0]])
        w = unit(np.array([k[1], -k[0]]))
        residual = J @ (np.array([1.0, 0.0]) + (P - 2 * Q) / np.sqrt(np.sin(np.pi / n)))
        return residual, w

    def check(self, n, T, S):
        residual, w = self.calculation(n, T, S)
        # Sample the sign of the projected response on both sides of the switch.
        E = np.r_[np.linspace(0, S, 501)[:-1], np.linspace(S, T, 501)[1:]]
        a, b = self.state(E)[2:4]
        signed = w @ self.jp(T)[0] @ np.stack([-b, a])
        if not (min(signed[:500]) > 0 and max(signed[500:]) < 0):
            raise ValueError("multiple switches")
        if w[0] <= 0 or w[1] >= 0:
            raise ValueError("orientation")
        return residual, w

    def contact(self, n):
        t, b, _ = short(*self.start, n)
        T = min(anomaly(self.e, min(t, END)), END * 0.95)
        S = anomaly(self.e, self.clock(T) * b)

        def loss(x):
            T, fraction = x
            y, w = self.calculation(n, T, T * fraction)
            return y - NOISE * w

        for init in [[T, S / T], [T, 0.2], [min(1.5 * T, 0.99 * END), 0.5]]:
            sol = least_squares(
                loss,
                init,
                bounds=([1e-10, 0.00001], [END, 0.99999]),
                gtol=1e-13,
                ftol=1e-14,
                xtol=1e-14,
            )
            if sol.success and np.linalg.norm(sol.fun) < 1e-8:
                E, p = sol.x
                self.check(n, E, E * p)
                return E, E * p
        raise ValueError("contact did not converge")

    def at(self, n, T, S):
        def fun(X):
            y, w = self.calculation(n, T, X)
            return y @ np.array([-w[1], w[0]])

        root = least_squares(
            lambda x: np.array([fun(x[0])]),
            [S],
            bounds=([0.0], [T]),
            gtol=1e-13,
            ftol=1e-14,
            xtol=1e-14,
        )
        S = root.x[0]
        if abs(fun(S)) > 1e-8:
            raise ValueError("local optimum did not converge")
        y, w = self.check(n, T, S)
        if y @ w <= 0:
            raise ValueError("passed zero")
        return S, w, y @ w

    def tail(self, n, T, S):
        # Use a least-squares continuation on 16 bins with the sign of the force factored out.
        _, P = self.jp(T)
        _, Q = self.jp(S)
        rhs = -(np.array([1.0, 0.0]) * np.sqrt(np.sin(np.pi / n)) + P - 2 * Q)
        knot = np.linspace(T, END, 17)
        C = np.diff(self.state(knot)[6:], axis=1)
        a = np.linalg.lstsq(C, rhs, rcond=None)[0]
        if max(abs(a)) > 1.0 or np.linalg.norm(C @ a - rhs) > 1e-10:
            raise ValueError("tail cap")
        return a


def forecast(item):
    idx, start = item
    flight = Flight(*start)
    out = []
    for n in [256, 1024, 4096, 16384]:
        t0, b, rho = short(*start, n)
        info = {
            "index": idx,
            "e": start[0],
            "z": start[1],
            "v": start[2],
            "n": n,
            "short": t0,
            "b": b,
            "rho": rho,
        }
        try:
            T, S = flight.contact(n)
            time = flight.clock(T)
            rows = []
            for scale in (0.98, 1.0, 1.02):
                E = anomaly(start[0], time * scale)
                X, w, y = flight.at(n, E, S * E / T)
                a = flight.tail(n, E, X)
                row = dict(
                    info,
                    ok=1,
                    factor=scale,
                    time=time * scale,
                    E=E,
                    switch=flight.clock(X),
                    X=X,
                    wz=w[0],
                    wv=w[1],
                    distance=y,
                    tail=max(abs(a)),
                )
                row.update({f"u{k}": u for k, u in enumerate(a)})
                rows.append(row)
            out.extend(rows)
        except ValueError as exc:
            print("Withheld", idx, n, str(exc), flush=True)
            out.append(dict(info, ok=0))
    return out


def read(name):
    with (DATA / name).open() as file:
        return [{k: float(v) for k, v in row.items() if v != ""} for row in csv.DictReader(file)]


def record(name, rows, write=False):
    path = DATA / name
    if write:
        path.parent.mkdir(exist_ok=True)
        with path.open("w", newline="") as f:
            w = csv.DictWriter(
                f,
                fieldnames=list(dict.fromkeys(k for row in rows for k in row)),
                lineterminator="\n",
            )
            w.writeheader()
            w.writerows(rows)
    else:
        for i, (actual, want) in enumerate(zip(rows, read(name), strict=True)):
            assert actual.keys() == want.keys()
            for k, x in actual.items():
                assert abs(x - want[k]) <= 1.0e-9 + 1.0e-7 * abs(x), (i, k, x, want[k])
    print(name, len(rows), "rows")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pilot", action="store_true")
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--jobs", type=int, default=8)
    cli.add_argument("--centre", type=float, nargs=3, metavar=("ECCENTRICITY", "Z", "V"))
    cli.add_argument("--n", type=int, default=1024)
    args = cli.parse_args()
    if not __debug__ or args.jobs < 1:
        cli.error("Enable assertions and use a positive worker count.")
    if args.centre:
        e, z, v = args.centre
        if not (
            0 <= e < 1
            and (z or v)
            and np.isfinite(args.centre).all()
            and args.n >= 4
            and args.n % 4 == 0
        ):
            cli.error("Use a nonzero centre, 0 <= e < 1 and a multiple of four.")
        f = Flight(*args.centre)
        print("Leading time estimate", short(*args.centre, args.n)[0])
        try:
            T, S = f.contact(args.n)
            _, w = f.calculation(args.n, T, S)
            print("Predicted local contact time", f.clock(T), "unit direction", w)
            print("Assumes r = sin(pi/N)^2, delta = sin(pi/N)^(5/2), error = r sin(pi/N)/4.")
            print("Numerical prediction from the nominal flight. No finite guarantee.")
        except ValueError as exc:
            print("Withheld", exc)
    else:
        items = list(enumerate(cases()))
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            plans = [
                row
                for part in pool.map(forecast, items[:4] if args.pilot else items)
                for row in part
            ]
        if args.pilot:
            for row in plans:
                if row.get("factor") == 1:
                    print(
                        *(
                            round(row[k], 6)
                            for k in ["index", "n", "short", "time", "switch", "wz", "wv", "tail"]
                        )
                    )
        else:
            record("plans.csv", plans, args.write)
