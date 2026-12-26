from math import cos, pi

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import linprog

from physics import DATA, H, U, Z

e = 0.0214
N = 12
U0 = 0.012
width = (2 * pi - U0) / N


def compute(side, x, c):
    phi = (1.212 if side == 1 else 5.086) + x

    def rhs(u, y, f):
        s = 1 - e * cos(phi + u)
        z, v = y[:2]
        d = s * s / 4 + z * z
        F = -s * z / d**1.5
        j = np.array([[0, s], [s * (2 * z * z - s * s / 4) / d**2.5 * (1 + 0.001 * f), 0.0]])
        return [s * v, F * (1 + 0.001 * f), *(j @ y[2:].reshape(2, 2)).ravel()]

    v = np.array([Z + 0.95 * H * side, -U * side, 1, 0, 0, 1])
    v = solve_ivp(rhs, (0, U0), v, args=(0,), method="DOP853", rtol=1e-13, atol=1e-15).y[:, -1]
    blocks = []
    initial = v[:2]
    for i, f in enumerate(c):
        sol = solve_ivp(
            rhs,
            (U0 + i * width, U0 + (i + 1) * width),
            v,
            args=(f,),
            method="DOP853",
            rtol=1e-13,
            atol=1e-15,
            dense_output=True,
        )
        r, w = np.polynomial.legendre.leggauss(24)
        us = U0 + (i + (1 + r) / 2) * width
        z, _, M0, M1, _M2, _M3 = sol.sol(us)
        s = 1 - e * np.cos(phi + us)
        blocks.append(
            np.array([-M1, M0]) @ (-0.001 * s * z / (s * s / 4 + z * z) ** 1.5 * w) * width / 2
        )
        v = sol.y[:, -1]
    Y = v[2:].reshape(2, 2)
    return v[:2], Y @ np.column_stack(blocks), Y, initial


def gap(x, c):
    y1, J1, _Y1, s1 = compute(1, x, c[:N])
    y2, J2, _Y2, s2 = compute(-1, x, c[N:])
    return y1 - y2, np.column_stack((J1, -J2)), np.stack((s1, s2))


def fit(x):
    c = np.zeros(2 * N)
    for it in range(5):
        d, J, start = gap(x, c)
        I = np.eye(2 * N)
        A = np.column_stack((np.vstack((I, -I)), -np.ones(4 * N)))
        c = (
            linprog(
                np.r_[np.zeros(2 * N), 1.0],
                A,
                -np.r_[c, -c],
                np.column_stack((J, np.zeros(2))),
                -d,
                bounds=(None, None),
            ).x[:-1]
            + c
        )
    Q = np.linalg.pinv(J)
    dx = (gap(x + 0.00001, c)[0] - gap(x - 0.00001, c)[0]) / 0.00002
    slope = -Q @ dx
    print(
        "fit",
        x,
        c.max(),
        c.min(),
        "gap",
        d,
        "sens",
        dx,
        "slopes",
        abs(slope).max(),
        "range",
        np.max(abs(c) + np.sum(abs(Q), axis=1) * 0.00022 + 0.007 * abs(slope)),
    )
    print("starts", start, "max", np.sum(abs(Q), axis=1).max())
    return np.column_stack((c, slope, Q)), start


if __name__ == "__main__":
    data, begin = fit(0.003)
    np.savetxt(DATA / "fit.csv", data, fmt="%.16g", delimiter=",")
    np.savetxt(DATA / "start.csv", begin, fmt="%.17g", delimiter=",")
