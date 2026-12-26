"""Circular reference measurement and nonlinear tests for theorem.md."""

import argparse
import itertools

import numpy as np

PI = np.pi
OMEGA = np.sqrt(8.0)
A = 2 * PI * OMEGA
C, S = np.cos(A), np.sin(A)
B = np.array([[C, -S / OMEGA], [S, C / OMEGA]])
TILT = 0.43
LO, HI = 0.01304, 0.01344
LIMIT = 0.01341576587783077
W = np.array([1.0, TILT]) @ B
NORM = np.linalg.norm(W)
N0 = np.linalg.norm(B[0])


def scales(n):
    return np.sin(PI / n), 5 + np.cos(PI / n) / OMEGA


def decision(n, r, delta, observed, H):
    """Return the deciding score, given a target state and one reference reading."""
    s, g = scales(n)
    P, Y = (B @ np.asarray(observed)) / r
    if abs(P) > 0.15:
        return P
    ga = g if Y >= 5 else 10 - g
    lam = ga / g
    return P + TILT * (Y - ga) - lam * (NORM * H / r - s - TILT * g) - 6.42 * delta * lam * s


def radius_interval(s, r):
    dr = 3 * 18 * 6 * 343 * r**2
    return (s / N0 + np.array([-dr, dr])) * r / 4


def status(s, d):
    if d <= LO * s:
        return "guaranteed"
    if d >= HI * s:
        return "impossible to guarantee"
    return "unresolved"


def flight(p, g, r, signal):
    """Full nonlinear motion in scaled units, restarting at each force jump."""
    from scipy.integrate import solve_ivp

    x = np.array([p, g], float)
    h = np.arctan(TILT)
    ends = [0.0, *[j * PI + t for j in range(6) for t in (0.0, h) if j * PI + t > 0], A]
    for index, (a, b) in enumerate(itertools.pairwise(ends)):
        flag = -1 if index % 2 == 0 else 1

        def fun(t, x, flag=flag):
            z, v = x
            return [v, -(1 + signal(t, flag)) * z / (1 + 4 * (r * z) ** 2) ** 1.5]

        ans = solve_ivp(fun, (a, b), x, method="DOP853", rtol=6e-14, atol=1e-15, max_step=0.1)
        assert ans.success
        x = ans.y[:, -1]
    return r * x * np.array([1.0, OMEGA])


def indistinguishable(n, r):
    s, g = scales(n)
    I = A / 2 - np.sin(2 * A) / 4
    J = S**4 / 2
    K = S**2 / 2
    L = A / 4 - np.sin(4 * A) / 16
    a, b = np.linalg.solve([[I, J], [K, L]], [0.5 / g, 0])
    assert a + abs(b) + HI / 2 < 0.0181
    paths = []
    for sign in [1, -1]:
        row = []
        for ch in [1, -1]:

            def law(t, flag, sign=sign, ch=ch):
                return -sign * s * (a + b * np.sin(2 * t) + ch * HI / 2 * flag)

            row.append(flight(sign * s if ch == 1 else s, g, r, law))
        paths.append(row)
    return np.array(paths)


def compare(delta=0.001):
    n, r = 256, 1e-5
    s, g = scales(n)
    emin, emax = radius_interval(s, r)
    # Constant positive corrections make the negative top label harder.
    for ppm in [0, 70, 80, 100, 160]:
        target = flight(-s, g, r, lambda t, f: delta)
        ref = flight(s, g, r, lambda t, f, ppm=ppm: delta - ppm * 1.0e-6)
        old = B[0] @ target / r - (5 / g) * (B[0] @ ref / r - s)
        new = decision(n, r, delta, target, W @ ref / NORM)
        old_clear = (-old - (1 + 5 / g) * N0 * emin / r) / s
        new_clear = (-new - 2 * NORM * emax / r) / s
        print(f"{ppm:3} ppm   earlier clearance {old_clear: .8f}   revised {new_clear: .8f}")
        assert new_clear > 0
        if ppm == 160:
            assert old_clear < 0


def verify():
    for n in [256, 260, 512, 1024, 4096, 16384]:
        s, g = scales(n)
        delta = min(0.001, s / 12.5) if n > 256 else 0.001
        r = delta / 100
        assert 12 * delta <= s <= 13 * delta
        z = indistinguishable(n, r)
        obs = z.mean(axis=0)
        half = np.linalg.norm(z[0] - obs, axis=1)
        emin, emax = radius_interval(s, r)
        print(f"{n:5} labels   half distances / noise lower bound", half / emin)
        if n == 256:
            print("Two possible endpoints for each channel", repr(z))
            print("Midpoints", repr(obs), "noise bracket", emin, emax)
        assert max(half) < emin
        # A sensor error aligned to w_b is worst for (5). Exercise both arc branches.
        theta = 2 * PI * (np.arange(n) + 0.5) / n
        ps = np.cos(theta)
        gs = 5 + np.sin(theta) / OMEGA
        for k in [-1, 1]:
            # Oscillator plus bounded measurement displacements, nominal branch check.
            dur = np.array([[C, S], [-S * OMEGA, C * OMEGA]])
            ref = r * (dur @ [s, g])
            states = r * np.column_stack([ps, gs]) @ dur.T
            for p, X in zip(ps, states, strict=True):
                score = decision(n, r, delta, X + k * emax * W / NORM, ref @ W / NORM - k * emax)
                assert score * p > 0
    compare()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--n", type=int, default=256)
    cli.add_argument(
        "--ppm",
        type=float,
        help="individual allowance, default 1000 at N=256, otherwise 1e6 sin(pi/N)/12.5",
    )
    cli.add_argument("--radius", type=float, help="default delta/100")
    cli.add_argument("--difference", type=float, default=0, help="mismatch cap in ppm")
    cli.add_argument("--target", nargs=2, type=float, metavar=("HEIGHT", "VELOCITY"))
    cli.add_argument("--reference", type=float, help="reading along the printed unit vector")
    cli.add_argument("--test", action="store_true")
    args = cli.parse_args()
    if not __debug__:
        cli.error("Enable assertions.")
    if args.test:
        return verify()
    if args.n < 256 or args.n % 4:
        cli.error("Use a multiple of four at least 256.")
    s, g = scales(args.n)
    delta = (0.001 if args.n == 256 else s / 12.5) if args.ppm is None else args.ppm / 1.0e6
    r = delta / 100 if args.radius is None else args.radius
    d = args.difference / 1.0e6
    if not (
        0 < delta <= 0.001
        and 12 * delta <= s <= 13 * delta
        and 0 < r <= delta / 100
        and np.isfinite(d)
        and d >= 0
    ):
        cli.error(
            "Requires 0 < delta <= .001, 12 delta <= s <= 13 delta, 0 < r <= delta/100 and D >= 0."
        )
    if s < 1e-9 or r < 1e-200:
        cli.error("Use higher precision for this scale.")
    print(f"{args.n} labels, r = {r:.12g}, individual allowance {1.0e6 * delta:.10g} ppm")
    print(f"Guaranteed through {LO * s * 1.0e6:.9g} ppm. Impossible from {HI * s * 1.0e6:.9g} ppm.")
    print(f"Fine-grid estimate {LIMIT * s * 1.0e6:.9g} ppm. This is not a finite guarantee.")
    state = status(s, d)
    print(f"At {args.difference:.10g} ppm mismatch the result is {state}.")
    if (args.target is None) != (args.reference is None):
        cli.error("Supply both readings or neither.")
    if state != "guaranteed":
        return
    print(f"Reference label {args.n // 4 - 1}, initial state ({r * s:.12g}, {r * OMEGA * g:.12g})")
    print("Reference unit vector", *(f"{v:.16g}" for v in W / NORM))
    print("Conservative independent error allowance", f"{radius_interval(s, r)[0]:.12g}")
    if args.target is not None:
        if not np.all(np.isfinite([*args.target, args.reference])):
            cli.error("Supply finite readings.")
        value = decision(args.n, r, delta, args.target, args.reference)
        if not np.isfinite(value) or abs(value) < 0.00047 * s:
            cli.error("Check the scale and measurement assumptions.")
        print("Initial height", "above" if value > 0 else "below", "the orbital plane.")


if __name__ == "__main__":
    main()
