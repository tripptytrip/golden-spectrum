"""Validated continuations to identical target endpoints in the eccentric problem."""

import csv

from flint import arb_series, ctx

from bounds import R, U, h, z0
from physics import DATA

E = R(".0214")
BEGIN = R(".012")
SPAN = (2 * R.pi() - BEGIN) / 12
CENTRE = R(".003")
RAD = R(".007")
BOX = R(".00022")
ORDER = 18
STEPS = 32
UNIT = R(0).union(1)
SYM = R(-1).union(1)


def read(name):
    with (DATA / (name + ".csv")).open() as file:
        rows = [[R(v) for v in row] for row in csv.reader(file)]
    n, m = (24, 4) if name == "fit" else (2, 2)
    assert len(rows) == n and all(len(row) == m for row in rows)
    return rows


def vector(y, s, sx, control):
    # Increments in eccentric anomaly. Two initial-state columns followed by
    # phase and the two control coordinates, all evaluated on the nominal path.
    z, v = y[:2]
    q, a, b, c = control
    d = s * s / 4 + z * z
    factor = d.rsqrt() / d
    F = -s * z * factor
    dz = (1 + q) * s * (2 * z * z - s * s / 4) * factor / d
    ds = (1 + q) * z * (s * s / 2 - z * z) * factor / d
    ans = [s * v, F * (1 + q)]
    for j in (2, 4, 6, 8, 10):
        ans.extend([s * y[j + 1], dz * y[j]])
    ans[6] += sx * v
    ans[7] += sx * ds + a * F
    ans[9] += b * F
    ans[11] += c * F
    return ans


def taylor(y, angle, control, p):
    ctx.cap = p + 1
    sx, cos = arb_series([angle, 1], prec=p).sin_cos()
    s, sx = 1 - E * cos, E * sx
    series = [arb_series([v], prec=p + 1) for v in y]
    for k in range(1, p + 1):
        ctx.cap = k
        coeff = vector(series, s, sx, control)
        for a, b in zip(series, coeff):
            assert b.prec >= k
            a[k] = b[k - 1] / k
    ctx.cap = ORDER + 2
    return series


def slab(y, angle, control, step):
    time = UNIT * step
    box = y
    sx, c = (angle + time).sin_cos()
    for _ in range(10):
        rhs = vector(box, 1 - E * c, E * sx, control)
        candidate = [a + time * b for a, b in zip(y, rhs)]
        if all(a.lower() < b.lower() and b.upper() < a.upper() for a, b in zip(box, candidate)):
            break
        box = [a + SYM * (R("1.2") * abs(b).upper() * step + R("1e-18")) for a, b in zip(y, rhs)]
    else:
        raise ArithmeticError("No local enclosure")
    series = taylor(y, angle, control, ORDER - 1)
    jet = taylor(box, angle + time, control, ORDER)
    end = []
    inside = []
    for a, b in zip(series, jet):
        ep = iv = b[ORDER]
        for k in range(ORDER - 1, -1, -1):
            ep = a[k] + step * ep
            iv = a[k] + time * iv
        end.append(ep)
        inside.append(iv)
    return end, inside


def column(side):
    start = read("start")[int(side < 0)]
    y = start + list(map(R, [1, 0, 0, 1, 0, 0, 0, 0, 0, 0]))
    phase = (R("1.212") if side > 0 else R("5.086")) + CENTRE
    step = SPAN / STEPS
    controls = read("fit")[:12] if side > 0 else read("fit")[12:]
    for i, row in enumerate(controls):
        control = [a / 1000 for a in row]
        for j in range(STEPS):
            angle = phase + BEGIN + (i * STEPS + j) * step
            y, inside = slab(y, angle, control, step)
            yield angle, step, control, inside, y


def up(x):
    return abs(x).upper()


def entry(side):
    # At anomaly advance 0.012, the opposite early correction has already ended.
    assert BEGIN * (1 - E) > R(".011491")
    phi = (R("1.212") if side > 0 else R("5.086")) + CENTRE + SYM * RAD
    time = (1 - E * (phi + BEGIN * UNIT).cos()) * BEGIN
    z = z0 + side * R(".95") * h
    v = -side * U
    d = R(".001")
    assert abs(z - z0) + U * time + (1 + d) * time * time < R(".00025")
    # Bound the velocity contribution of the two equal-duration, opposite corrections.
    ztube = z + v * time * UNIT - (1 + d) * time**2 * UNIT
    a = (1 - E * (phi + BEGIN * UNIT).cos()) / 2
    mag = ztube / (a * a + ztube * ztube) ** R("1.5")
    assert 1 < mag < 2
    pos = z + v * time - mag * (1 + SYM * d) * time**2 / 2
    vel = v - mag * time + SYM * d * (mag.upper() - mag.lower()) * time / 2
    start = read("start")[int(side < 0)]
    return up(pos - start[0]), up(vel - start[1])


def linear(row, j):
    return up(row[6 + j]) * RAD + (up(row[8 + j]) + up(row[10 + j])) * BOX


def remainder(y, angle, step, control, dz, dv):
    z, v = y[:2]
    s = 1 - E * (angle + step * UNIT).cos() + SYM * E * RAD
    z = z + SYM * dz
    d = s * s / 4 + z * z
    f = d.rsqrt() / d / d
    fz = up(s * (2 * z * z - s * s / 4) * f)
    fs = up(z * (s * s / 2 - z * z) * f)
    fzz = up(s * z * (9 * s * s / 4 - 6 * z * z) * f / d)
    fss = up(z * s * (9 * z * z / 4 - 3 * s * s / 8) * f / d)
    fzs = up((s * s / 2 - 3 * z * z - 5 * z * z * (s * s / 2 - z * z) / d) * f)
    ds = E * RAD
    err = ds * RAD / 2
    q, a, b, c = control
    change = up(a) * RAD + (up(b) + up(c)) * BOX
    assert up(q) + change < R(".00073")
    r1 = up(v) * err + ds * dv
    r2 = (1 + q) * (fs * err + (fzz * dz * dz + 2 * fzs * dz * ds + fss * ds * ds) / 2) + change * (
        fz * dz + fs * ds
    )
    return r1, r2


def certify(side, verbose=False):
    q0, q1 = entry(side)
    if verbose:
        print("entry", float(q0), float(q1))
    for i, (angle, step, control, y, end) in enumerate(column(side)):
        a, c, b, d = map(up, y[2:6])
        x0, x1 = linear(y, 0), linear(y, 1)
        w0, w1 = q0, q1
        for _ in range(12):
            dz = x0 + a * w0 + b * w1
            dv = x1 + c * w0 + d * w1
            r1, r2 = remainder(y, angle, step, control, dz, dv)
            z = q0 + step * (d * r1 + b * r2)
            v = q1 + step * (c * r1 + a * r2)
            if z < w0 and v < w1:
                break
            w0 = q0 + (z - q0) * R("1.2")
            w1 = q1 + (v - q1) * R("1.2")
        else:
            raise ValueError((i, float(w0), float(w1)))
        q0, q1 = z.upper(), v.upper()
        if verbose and (i + 1) % STEPS == 0:
            print(i, *[f"{float(x):.3g}" for x in (x0, x1, dz, dv, q0, q1)])
    err = [up(end[j + 2]) * q0 + up(end[j + 4]) * q1 for j in (0, 1)]
    return end, err


def check(verbose=False):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    plus, pe = certify(1, verbose)
    minus, me = certify(-1, verbose)
    diff = [x - y for x, y in zip(plus, minus)]
    bounds = []
    for j in (0, 1):
        gap = up(diff[j])
        phase = RAD * up(diff[6 + j])
        ctrl = BOX * (up(diff[8 + j] - (j == 0)) + up(diff[10 + j] - (j == 1)))
        total = gap + phase + ctrl + pe[j] + me[j]
        print(
            j,
            "initial gap, phase, control, two errors, total, radius",
            *[s.str(7) for s in (gap, phase, ctrl, pe[j], me[j], total, BOX)],
        )
        bounds.append(total)
    assert bounds[0] < R(".000100") and bounds[1] < R(".000026")
    assert all(x < BOX for x in bounds)
    return bounds


if __name__ == "__main__":
    check(True)
