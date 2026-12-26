"""Finite checks of the decision rules and of the force response."""

import ctypes as ct
import itertools
import subprocess
import tempfile
from itertools import combinations

import numpy as np

from design import Rule, anchor, sign_vector, worst
from model import (
    HERE,
    KNOWN,
    D,
    blocks,
    calibrate,
    histories,
    i,
    inputs,
    offsets,
    response,
    simulate,
    split,
)


def best_by_breakpoints(lo, hi, h):
    best = -np.inf
    for sign in [-1.0, 1.0]:
        points = [0.0, 1.0]
        for levels in [lo, hi]:
            slope = -levels - sign * h
            for j, k in combinations(range(len(h)), 2):
                den = slope[j] - slope[k]
                if den != 0:
                    a = (levels[k] - levels[j]) / den
                    if 0 < a < 1:
                        points.append(a)
        for a in points:
            margin = (min((1 - a) * hi - sign * a * h) - max((1 - a) * lo - sign * a * h)) / 2
            best = max(best, margin)
    return best


def geometry(rng):
    total = 0
    for k in (2, 5, 11):
        for _ in range(32):
            h = rng.normal(size=(k, 5))
            if _ == 0:
                h.fill(1.0)
            lo = rng.normal(size=k)
            hi = lo + rng.uniform(-0.2, 1.5, k)
            for ref, (m, c, t) in enumerate(calibrate(lo, hi, h)):
                optimum = best_by_breakpoints(lo, hi, h[:, ref])
                assert abs(m - optimum) < 1.0e-12
                assert (
                    abs(
                        np.min(
                            np.minimum(
                                (1 - abs(c)) * hi - c * h[:, ref] - t,
                                t + c * h[:, ref] - (1 - abs(c)) * lo,
                            )
                        )
                        - m
                    )
                    < 1.0e-12
                )
                total += 1
    print(total, "affine optima agree with all breakpoints")
    count = 0
    for n in [8, 16, 32]:
        for d in [4, 8]:
            histories = np.array(list(itertools.product([-1.0, 1.0], repeat=d)))
            for _ in range(15):
                y = rng.normal(size=n)
                s = int(rng.integers(0, n // 2))
                yes, no = split(n, s)
                dx = rng.normal(size=(n, d)) * 0.05
                y[yes] += rng.uniform(0.5, 6.0)
                scenarios = y + histories @ dx.T
                lo, hi = offsets(y, dx, s)
                for j in range(n):
                    rule = anchor(lo, hi, j)
                    check = rule.score(scenarios, yes, no).min()
                    got, _victim, code = worst(y, dx, yes, no, rule)
                    attained = rule.score((y + dx @ sign_vector(code, d // 4))[None, :], yes, no)[0]
                    assert (
                        max(abs(got - check), abs(got - rule.margin), abs(got - attained)) < 1.0e-12
                    )
                    count += 1
                rule = Rule(0, -0.013)
                assert (
                    abs(rule.score(scenarios, yes, no).min() - worst(y, dx, yes, no, rule)[0])
                    < 1.0e-12
                )
    print(count, "reference and sign-history comparisons passed")


def complex_step(cfg, e):
    with tempfile.TemporaryDirectory() as td:
        so = td + "/check.so"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++17",
                "-ffp-contract=off",
                "-fopenmp",
                "-shared",
                "-fPIC",
                str(HERE / "check.cpp"),
                "-o",
                so,
            ],
            check=True,
        )
        fn = ct.CDLL(so).imaginary
        fn.argtypes = [i, i, ct.c_double, D, i, D, i, D, D]
        fn.restype = None
        g, rr, n, d = cfg
        out = np.empty((len(e), n, 2))
        fn(1024, n, d, g, len(g), rr, len(rr), e, out)
    return out


def mechanics(rng):
    # Independently perturb all quarters together in a random real direction.
    errors = []
    real = []
    for tag in ("pilot", "stress"):
        g, rr, n, d = inputs(tag)
        cfg = (g[:4], rr, n, d)
        z = simulate(cfg, KNOWN, 0.001)
        maps = blocks(cfg)
        e = rng.uniform(-1, 1, (len(z), 32))
        forward = complex_step(cfg, e)
        step = 1.0e-7
        a = histories(cfg, e * step, 1024)
        b = histories(cfg, -e * step, 1024)
        z0 = histories(cfg, e * 0.0, 1024)
        assert np.max(abs(z0 - z[:, 0])) < 1.0e-11
        for j in range(len(z)):
            w = rng.normal(size=2)
            w /= np.linalg.norm(w)
            t = 4 << (j % 4)
            derivative = response(maps[j // 4, :t], w) @ e[j, :t]
            observed = ((a[j] - b[j]) @ w) / (2 * step)
            real.append(np.max(abs(derivative - observed)) / (1 + np.max(abs(derivative))))
            errors.append(np.max(abs(derivative - forward[j] @ w)) / (1 + np.max(abs(derivative))))
    print("real step of 1e-7, worst scaled discrepancy", max(real))
    print(len(errors), "rings, complex step worst scaled derivative discrepancy", max(errors))
    assert max(errors) < 2.0e-4


if __name__ == "__main__":
    rng = np.random.default_rng(26001246)
    geometry(rng)
    mechanics(rng)
