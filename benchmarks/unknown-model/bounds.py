"""Verified motion bounds for an unknown force and centre, in the documented units."""

from flint import arb as R
from flint import ctx

ctx.prec = 180

r = R("1e-5")
z0 = 1 / R(8).sqrt()
h = r * (R.pi() / 256).sin()
U = r * (R.pi() / 256).cos()
f = 8 / (3 * R(3).sqrt())
A = f / 1000
M = 2 + A
L = R(5)
J = R(".04")
W = R(".00025")
B = R(".001525")
g = R("1.9984")
P = R(5)
FAMILIES = ("flat", "rate", "position", "witness", "known_flat")


def norm(l):
    return (1 + l * l).sqrt()


def margin(t, d, k, kind):
    # d, k are fractions of h. The score is unnormalised.
    l = t / 2
    base = (1 - d) * h - U * l - k * h * norm(l) - A * t * t / 4
    if kind == "flat":
        return base
    if kind == "rate":
        return base - J * t**3 / 12
    if kind == "position":
        return base - L * (U * t**3 / 12 + M * t**4 / 24)
    if kind == "witness":
        return base + L * h * t * t / 4 - L * g * t**4 / 24
    if kind == "known_flat":
        # Maximal signed separation under a given constant acceleration.
        ell = (t + U / A) / 2
        for _ in range(8):
            ell = (t + (U - k * h * ell / norm(ell)) / A) / 2
        assert 0 < ell < t
        val = (1 - d) * h - U * (t - ell) - k * h * norm(ell) - A * ((t - ell) ** 2 + ell**2) / 2
        slope = U + A * (t - 2 * ell) - k * h * ell / norm(ell)
        return val.union(val + slope * slope / (4 * A))
    raise ValueError(kind)


def bracket(d, k, kind):
    a, b = R(".0066"), R(".014")
    assert margin(a, d, k, kind) > 0 and margin(b, d, k, kind) < 0
    for _ in range(80):
        t = (a + b) / 2
        val = margin(t, d, k, kind)
        if val > 0:
            a = t
        elif val < 0:
            b = t
        else:
            break
    return a.union(b)


def calibration_fraction(t, k, kind):
    return margin(t, R(0), k, kind) / h


def verify():
    u = R(".014")
    quarter = R(".25")
    assert z0 > R(".35")
    assert U / A < R(".0066") and U / R(".00757") < B
    assert margin(R(".0066"), quarter, quarter, "flat") > 0
    assert h - U * u / 2 - A * u * u / 4 + U * U / (4 * A) < 0
    assert r + h / 4 + U * u + M * u * u / 2 < W
    assert A > L * h
    # Contact-time ranges for all d and k between 0 and 1/4.
    a, b = R(".00757"), R(".01251")
    bpos = R(".01193")
    assert margin(a, quarter, quarter, "rate") > 0
    assert margin(b, R(0), R(0), "flat") < 0
    assert margin(a, quarter, quarter, "position") > 0
    assert margin(bpos, R(0), R(0), "witness") < 0
    assert U / b - h / 8 - J * b / 2 > 0
    assert U / bpos - h / 8 - L * g * bpos**2 / 6 - L * h > 0
    # Convex upper bounds on the force offsets reach their maxima at endpoints.
    for t in [a, b]:
        assert U / t + J * t / 2 < B
    for t in [a, bpos]:
        assert U / t + L * g * t**2 / 3 + L * h < B
    # The histories have decreasing relative heights through contact.
    assert B < A - L * h
    assert 1 < f - B < f + B < 2 and 1 < g - B < g + B < 2
    assert z0 - g * bpos**2 / 2 - h > R(".30")
    # Common continuation after contact.
    assert P + u < 2 * R.pi() and u * P / 2 < 1
    assert 6 / P**2 < R(".25")
    assert g / R(".3") < 7
    assert B + 7 * h + 6 * h / P**2 < A
    # The original nonlinear force and the matching linear force fit the position family.
    x = (z0 - W).union(z0 + W)
    base = R(".25") + x * x
    assert 1 < x / base ** R("1.5") < 2
    assert abs(2 * x * x - R(".25")) / base ** R("2.5") < L
    assert f / z0 < L and 1 < f * x / z0 < 2
    # The calibrated comparison at the same chosen schedule.
    t = R(".0094")
    assert margin(R(".00911850"), quarter, quarter, "known_flat") < 0
    for kind in ("position", "rate"):
        assert margin(t, R(".05"), quarter, kind) / norm(t / 2) > R("1.63e-9")
    assert margin(R(".00951939"), R(".05"), quarter, "position") > 0
    assert margin(R(".00951939"), R(".05"), quarter, "rate") > 0
    assert R(".06332") < calibration_fraction(t, quarter, "position") < R(".06333")
    assert R(".06350") < calibration_fraction(t, quarter, "witness") < R(".06351")
    assert B + 6 * h / P**2 < A
    # Error cost from an imperfect clock at the proposed schedule.
    assert (U + M * (t + R("1e-8") + t / 2)) * R("1e-8") < R("2.83e-10")


def guarded_limits():
    # Calibrated protocol. Early observation time t, no timing error for the collision.
    t = R(".0094")
    eps = h / 4
    d = R(".05")
    ell = t / 2
    n = norm(ell)
    jstar = 12 * margin(t, d, R(".25"), "flat") / t**3
    jinner = L * (U + M * t / 2)
    assert jinner > J
    allowed = 2 * jstar - jinner
    glower = g - B - A
    other = 2 * jstar - L * (U + glower * t / 2)
    b = U / t - eps / (2 * n)
    assert R(".07070959") < jstar < R(".07070960")
    assert R(".09433301") < allowed < R(".09433302")
    assert R(".09447881") < other < R(".09447882")
    assert R(".10141919") < 2 * jstar - J < R(".10141920")
    # Both opposing accelerations stay within B of -g.
    assert (
        0 < b - L * (U * t / 2 + glower * t * t / 6) < b + L * (U * t / 2 + glower * t * t / 3) < B
    )
    assert 0 < b - other * t / 2 < b + other * t / 2 < B
    assert other > J and other > L * U
    assert b + jstar * t / 2 < B
    # Instrument version also tolerates clock error.
    dt = R("4e-9")
    loss = (U + M * (t + ell + dt)) * dt / n
    inner = (jstar - jinner) * t**3 / (12 * n) - loss
    outer = (R(".09") - jstar) * t**3 / (12 * n) + loss
    assert outer + R("1e-14") < R(".012") * h < inner - R("1e-14")
    return jstar, allowed, other, 2 * jstar - J, outer / h, inner / h


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    verify()
    print("Guard limits", *[x.str(13) for x in guarded_limits()])
    print("Half-gap", h, "acceleration noise", A)
    for d in ["0", ".05", ".10", ".125", ".25"]:
        print("Centre uncertainty / h", d)
        for name in FAMILIES:
            print(name, bracket(R(d), R(".25"), name).str(17))
