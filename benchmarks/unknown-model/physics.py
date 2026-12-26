"""Numerical formulas for planning. Use bounds.py for the interval enclosures."""

from math import cos, hypot, pi, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
N = 256
R = 1.0e-5
Z = 1 / sqrt(8)
H = R * sin(pi / N)
U = R * cos(pi / N)
F = 8 / (3 * sqrt(3))
A = F / 1000
K = 5.0
J = 0.04
G = 1.9984
B = 0.001525
P = 5.0
M = 2 + A


def design(t, d, k, kind, bias=0.4):
    """Return unit-projection clearance and tilt. d and k are fractions of H."""
    l = t / 2
    if kind == "constant":
        for _ in range(10):
            l = max(t / 2, min(t, (t + (U - bias * t - k * H * l / hypot(1, l)) / A) / 2))
    extra = 0.0
    if kind == "constant":
        extra = bias * t * abs(t / 2 - l)
    elif kind == "rate":
        extra = J * t**3 / 12
    elif kind == "position":
        extra = K * (U * t**3 / 12 + M * t**4 / 24)
    elif kind == "witness":
        extra = K * (G * t**4 / 24 - H * t * t / 4)
    elif kind != "flat":
        raise ValueError(kind)
    return ((1 - d) * H - U * (t - l) - A * ((t - l) ** 2 + l * l) / 2 - extra) / hypot(
        1, l
    ) - k * H, l


def contact(d, k, kind, bias=0.4):
    a, b = 0.0066, 0.014
    for _ in range(55):
        t = (a + b) / 2
        if design(t, d, k, kind, bias)[0] > 0:
            a = t
        else:
            b = t
    return t, design(t, d, k, kind, bias)[1]


def calibration(d=0.25, k=0.25):
    rate = contact(d, k, "rate")[0]
    safe = min(rate, contact(d, k, "position")[0])
    upper = min(rate, contact(d, k, "witness")[0])
    return safe, upper


def offsets(t, d, k, kind, bias=0.4):
    l = design(t, d, k, kind, bias)[1]
    coeff = U / t - k * H / (2 * hypot(1, t / 2))
    b = min(bias, coeff) if kind == "constant" else coeff
    return l, b
