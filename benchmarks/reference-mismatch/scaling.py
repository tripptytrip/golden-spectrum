"""Compute the moving-centre limit from the centre alone. Test paired flights."""

import argparse

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from wider import DATA, m, record

TAU = 2 * np.pi
EXAMPLES = ((0.0, 0.09, 0.71), (0.2, 0.13, 1.05), (0.33, -0.16, 1.38))
SOLVER = {"method": "DOP853", "max_step": 0.025, "rtol": 1.0e-13, "atol": 2.0e-15}


def physical(e, t, z):
    rate = 1 - e * np.cos(t)
    u = (0.5 * rate) ** 2 + z**2
    return rate, -z / u**1.5, (3 * z**2 / u - 1.0) / u**1.5


def centre(e, z0, v0):
    # Use eccentric anomaly. Include the response to a unit constant multiplier.
    def rhs(t, y):
        z, v = y[:2]
        rate, f, fz = physical(e, t, z)
        J = y[2:].reshape(2, 3)
        return rate * np.r_[v, f, J[1], fz * J[0] + [0.0, 0.0, f]]

    ans = solve_ivp(rhs, (0, TAU), [z0, v0, 1, 0, 0, 0, 1, 0], dense_output=True, **SOLVER)
    assert ans.success
    J = ans.y[2:, -1].reshape(2, 3)[:, :2]
    assert abs(np.linalg.det(J) - 1) < 1e-10

    def response(t):
        y = ans.sol(t)
        j = y[2:].T.reshape(-1, 2, 3)
        post = J @ np.linalg.inv(j[:, :, :2])
        rate, f, _ = physical(e, t, y[0])
        k = post[:, :, 1] * (rate * f).reshape(-1, 1)
        prefix = (post @ j[:, :, 2:])[:, :, 0]
        return k, prefix

    return J, response


def direction(t):
    return np.array([np.cos(t), np.sin(t)])


def optimal(J, response):
    # Integrate sign(w.k) k using a primitive between sign changes.
    grid = np.linspace(0, TAU, 4097)
    k, _ = response(grid)
    sigma = 0.25 / np.linalg.norm(np.linalg.inv(J)[0])
    v = J[:, 0]

    def support(w):
        values = k @ w
        ids = np.flatnonzero((values[:-1] >= 0) != (values[1:] >= 0))
        cuts = np.array(
            [
                0.0,
                *[brentq(lambda t: response(t)[0][0] @ w, grid[i], grid[i + 1]) for i in ids],
                TAU,
            ]
        )
        cuts = np.unique(cuts)
        signs = np.sign(response(0.5 * (cuts[1:] + cuts[:-1]))[0] @ w)
        q = signs @ np.diff(response(cuts)[1], axis=0)
        return q, cuts, signs

    def evaluate(angle):
        w = direction(angle)
        q, cuts, signs = support(w)
        d = (v @ w - 2 * sigma) / (q @ w)
        residual = v - d * q
        return direction(angle + np.pi / 2) @ residual, d, w, q, cuts, signs

    # At the optimum the residual equals 2 sigma w. This is also an upper witness.
    phase = np.arctan2(v[1], v[0])
    step = np.arccos(2 * sigma / np.linalg.norm(v))
    t = brentq(lambda a: evaluate(a)[0], phase - step, phase + step, xtol=1e-14)
    _, d, w, q, cuts, signs = evaluate(t)
    assert d > 0 and np.linalg.norm(v - d * q - 2 * sigma * w) < 1e-9
    return d, w, sigma, q, cuts, signs


def laws(J, response, d, q, cuts, signs):
    # Generate a bounded b with Kb = -(v - d Kh)/2.
    edges = np.linspace(0, TAU, 13)
    columns = np.diff(response(edges)[1], axis=0)
    b = np.linalg.lstsq(columns.T, (d * q - J[:, 0]) / 2, rcond=None)[0]
    edges_all = np.union1d(edges, cuts)
    mid = 0.5 * (edges_all[1:] + edges_all[:-1])
    shared = b[np.searchsorted(edges, mid) - 1]
    h = signs[np.searchsorted(cuts, mid) - 1]
    test = shared - d * h
    return edges_all, np.column_stack((test, shared, -test, -shared))


def simulate(e, z, v, n, d, edges, profiles):
    s = np.sin(np.pi / n)
    r = s * s
    delta = s**2.5
    assert np.max(np.abs(profiles)) * r * s <= delta
    assert np.max(np.abs(profiles[:, 0] - profiles[:, 1])) <= d + 1e-12

    def rhs(t, y, eta=0.0):
        Z, V = y.reshape(2, -1)
        rate, f, _ = physical(e, t, Z)
        return rate * np.r_[V, f * (1.0 + eta)]

    theta = TAU * (np.arange(n) + 0.5) / n
    nominal = solve_ivp(
        rhs, (0, TAU), np.r_[z + r * np.cos(theta), v + r * np.sin(theta)], t_eval=[TAU], **SOLVER
    )
    assert nominal.success
    radius, _ = m.radius(nominal.y[:, -1].reshape(2, n).T.copy(), n // 4)
    # m.radius labels N/4 through 3N/4-1 positive. Swapping classes preserves the radius.
    state = np.r_[
        z + r * s * np.array([1.0, 1.0, -1.0, 1.0]), np.full(4, v + r * np.cos(np.pi / n))
    ]
    for a, b, laws_at_t in zip(edges, edges[1:], profiles):
        result = solve_ivp(rhs, (a, b), state, args=(r * s * laws_at_t,), t_eval=[b], **SOLVER)
        assert result.success
        state = result.y[:, -1]
    result = state.reshape(2, 4)
    half = np.linalg.norm(result[:, :2] - result[:, 2:], axis=0) / 2
    return radius / 4, half


def run():
    rows = []
    for e, z, v in EXAMPLES:
        J, response = centre(e, z, v)
        d, w, sigma, q, cuts, signs = optimal(J, response)
        print("centre", e, z, v, "coefficient", d, "projection", w, "sigma", sigma, flush=True)
        for n in (256, 512, 1024, 2048):
            for mode in (0, 1, 2):
                # 0 = first contact, 1 = increase amplitude, 2 = redirect the spare budget.
                factor = 1.0 if mode == 0 else 1.02
                amp = d * (factor if mode == 1 else 1.0)
                edges, law = laws(J, response, amp, q, cuts, signs)
                expected = np.linalg.norm(J[:, 0] - amp * q) / (2 * sigma)
                if mode == 2:
                    # Preserve the sign history and add a small differential component
                    # directed precisely along the remaining endpoint separation.
                    tau = min(0.99, 0.01 * d / max(abs(law[:, 1])))
                    law += tau * law[:, 1, None] * np.array([1.0, -1.0, -1.0, 1.0])
                    expected = 1 - tau
                eps, half = simulate(e, z, v, n, d * factor, edges, law)
                rows.append(
                    {
                        "e": e,
                        "z": z,
                        "v": v,
                        "n": n,
                        "coefficient": d,
                        "wz": w[0],
                        "wv": w[1],
                        "sigma": sigma,
                        "mode": mode,
                        "factor": factor,
                        "epsilon": eps,
                        "ratio_T": half[0] / eps,
                        "ratio_R": half[1] / eps,
                        "expected": expected,
                    }
                )
                print(n, mode, half / eps, expected, flush=True)
                if n == 2048 and mode == 0:
                    assert max(abs(half / eps - 1)) < 0.0013
                if mode == 2:
                    assert max(half / eps) < 1
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    cli.add_argument(
        "--centre",
        nargs=3,
        type=float,
        metavar=("ECCENTRICITY", "HEIGHT", "VELOCITY"),
        help="coefficient at pericentre, after one period",
    )
    args = cli.parse_args()
    if not __debug__:
        cli.error("Enable assertions.")
    if args.centre is not None:
        e, z, v = args.centre
        if not (np.isfinite(args.centre).all() and 0 <= e < 1 and (z != 0 or v != 0)) or args.write:
            cli.error("Use a moving centre, 0 <= eccentricity < 1, and omit --write.")
        J, response = centre(e, z, v)
        d, w, sigma, *_ = optimal(J, response)
        print("Unit reference direction", *w)
        print("Leading noise radius", sigma, "times r sin(pi/N)")
        print("Leading mismatch limit", d, "times r sin(pi/N)")
        print(
            "Time-only corrections in the limit specified in moving-centre.md. No finite guarantee."
        )
    else:
        record(DATA / "scaling.csv", run(), args.write)
