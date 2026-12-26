"""Check the CLI branches and stress every finite label with nonlinear motion."""

from contextlib import redirect_stdout
from decimal import Decimal as D
from io import StringIO

import numpy as np
from scipy.integrate import solve_ivp

from bounds import R, base, delta, h, inner, optimal_value, outer, root
from instrument import schedule


def test_cli():
    with redirect_stdout(StringIO()):
        for frac in ("0", ".1", ".25", ".4", ".5", ".6", ".7"):
            assert schedule(D(frac))
            assert schedule(D(frac), D(".014")) is None
            assert schedule(D(frac), D(0))
        assert schedule(D(".25"), D(".006223005"), height=True)
        assert schedule(D(".25"), D(".006223009"), height=True) is None
        assert schedule(D(".25"), D(".011490765")) is None
        assert schedule(D(".25"), D(".01149076"), D(".0000001")) is None
        for B in (inner, outer):
            eps = 0.25 * h
            t = root(B, eps)
            assert optimal_value(t, B, eps)[0].contains(R(0))
    print("Instrument checks passed")


def stress(time, clock):
    with redirect_stdout(StringIO()):
        level, _ = schedule(D(".25"), D(time), D(clock))
    ell = float(optimal_value(R(time), outer, h / 4)[1])
    t = float(time)
    angle = (np.arange(256) + 0.5) * 2 * np.pi / 256
    signs = np.sign(np.cos(angle))
    state = np.r_[float(base) + 1.0e-5 * np.cos(angle), 1.0e-5 * np.sin(angle)]
    worst = np.inf
    for error in {float(clock), -float(clock), 0.0}:
        T = t + error
        X = state.copy()
        # Choose the first-order adverse sign separately for each label.
        for a, b, k in [(0.0, T - ell, 1.0), (T - ell, T, -1.0)]:

            def rhs(t, Y, k=k):
                z, v = Y.reshape(2, 256)
                return np.r_[v, -z * (1 + k * float(delta) * signs) / (0.25 + z * z) ** 1.5]

            ans = solve_ivp(
                rhs,
                (a, b),
                X,
                method="DOP853",
                max_step=0.0002,
                rtol=1.0e-13,
                atol=1.0e-15,
                t_eval=[b],
            )
            assert ans.success
            X = ans.y[:, -1]
        z, v = X.reshape(2, 256)
        clearance = signs * ((z - ell * v) / np.hypot(1, ell) - float(level)) - float(h) / 4
        worst = min(worst, min(clearance))
        assert min(clearance) > 0
    print("All 256 starts", time, "clock bound", clock, "worst remaining clearance", worst)


if __name__ == "__main__":
    test_cli()
    stress(".01149076", "0")
    stress(".011", ".0000001")
