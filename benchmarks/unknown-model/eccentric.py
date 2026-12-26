"""Bounds for an eccentric binary with unknown phase and multiplicative errors."""

from functools import lru_cache

from bounds import R, U, W, h, norm, r, z0

T = R(".0094")
END = R(".011491")
DELTA = R(".001")
E_MAX = R(".04")


def tube():
    # Holds up to the first exit, so no exit occurs by END.
    a = ((1 - E_MAX) / 2).union((1 + E_MAX) / 2)
    z = (z0 - W).union(z0 + W)
    size = z / (a * a + z * z) ** R("1.5")
    assert 1 < size < 2
    assert r + h / 4 + U * END + (1 + DELTA) * END * END < W


@lru_cache
def intervals(count):
    assert count % 2 == 0

    def jerk(x):
        return x * x / 4 - x**3 / 6

    def force(x):
        return x * (1 - x) / 2

    grid = []
    for j in range(count):
        a, b = R(j) / count, R(j + 1) / count
        grid.append(
            (-1 if j < count // 2 else 1, a.union(b), jerk(b) - jerk(a), abs(force(b) - force(a)))
        )
    return grid


def enclose(e, phase, count, side=0, time=T, pair=False):
    """Return intervals for the worst sensor and disturbance on either sign, units of h.

    Here 'worst' means extremising the explicit residual term of the integral.
    The background itself depends on this choice. Enclose it for every allowed path.
    """
    assert e.upper() < R(".041")
    speed = 1 / (1 + (-e).union(e))
    if side:
        start = z0 + side * R(".95") * h
        v0 = -side * U
    else:
        start = (z0 - r - h / 4).union(z0 + r + h / 4)
        v0 = (-U).union(U)
    angle = phase + R(0).union(time) * speed
    a = (1 - e * angle.cos()) / 2
    speed = 1 / (2 * a)
    tube_z = (z0 - W).union(z0 + W)
    mag = tube_z / (a * a + tube_z * tube_z) ** R("1.5")
    acc = -mag * (1 + (-DELTA).union(DELTA))
    change = residual = velocity = R(0)
    initial = (R(".95") * h - U * time / 2) / norm(time / 2) / h - R(".25")
    for step, x, wj, wf in intervals(count):
        u = time * x
        angle = phase + u * speed
        sin, cos = angle.sin_cos()
        a = (1 - e * cos) / 2
        da = e * sin / (4 * a)
        z = start + v0 * u + acc * u * u / 2
        v = v0 + acc * u
        den = a * a + z * z
        weight = 1 / (den * den * den.sqrt())
        df = (3 * a * z * da + (2 * z * z - a * a) * v) * weight
        change += wj * df
        size = z / (den * den.sqrt())
        residual += wf * DELTA * size
        if pair:
            velocity -= size * (1 - DELTA * side * step) / count
    margins = tuple(
        initial - (time * time * residual + s * time**3 * change) / norm(time / 2) / h
        for s in (1, -1)
    )
    if pair:
        return margins[int(side < 0)], velocity
    return margins


def partition(max_e, shift="0", slack="0", time=T, bit=None):
    """Prove a strict signed margin over the whole parameter rectangle."""
    target = R(shift)
    stack = [(R(0), R(max_e), R(i) / 16, R(i + 1) / 16, 0) for i in range(16)]
    lower = R(1)
    leaves = depth = 0
    while stack:
        a, b, p, q, j = stack.pop()
        count = 2 if j < 14 else (8 if j < 20 else (32 if j < 26 else 64))
        plus, minus = enclose(a.union(b), 2 * R.pi() * p.union(q), count, time=time)
        if bit is None:
            bound = (plus - target).min(minus + target)
        else:
            # At the initial epoch, which signs can a noisy radial sensor report?
            sin, cos = (2 * R.pi() * p.union(q)).sin_cos()
            growth = a.union(b) * sin / (2 * (1 - a.union(b) * cos))
            allowed = []
            if not growth < -R(bit):
                allowed.append(-target)
            if not growth > R(bit):
                allowed.append(target)
            bound = R(10)
            for bias in allowed:
                bound = bound.min((plus - bias).min(minus + bias))
        if bound > R(slack):
            lower = lower.min(bound.lower())
            leaves += 1
            depth = max(j, depth)
        elif j >= 32:
            raise ValueError(
                f"Unresolved at {float(a)}, {float(2 * R.pi() * p)}, {float(bound.lower())}"
            )
        elif j % 2 == 0:
            m = (p + q) / 2
            stack.extend([(a, b, p, m, j + 1), (a, b, m, q, j + 1)])
        else:
            m = (a + b) / 2
            stack.extend([(a, m, p, q, j + 1), (m, b, p, q, j + 1)])
    return leaves, depth, lower


E = R(".0214")


def opposing(time, x, count):
    plus, a = enclose(E, R("1.212") + x, count, 1, time, True)
    minus, b = enclose(E, R("5.086") + x, count, -1, time, True)
    separation = R(".25") + (plus + minus) / 2
    ell = time / 2
    # y is half the height difference. Bracket the zero of (y' + ell y)/(n^2 t).
    direction = -U / time + (a - b) / 2 + h * separation / (2 * norm(ell))
    return separation, direction


# Each row bounds a continuous interval. Adjacent endpoints must meet.
WINDOWS = [
    (".0094", ".0094002", ".00476", ".00492", 256),
    (".0094002", ".009402", ".0044", ".0053", 64),
    (".009402", ".00941", ".0038", ".0062", 32),
    (".00941", ".0095", ".0025", ".007", 16),
    (".0095", ".011491", "-.004", ".010", 16),
]
SETTINGS = [
    (".00939", "0", ".0006", "2e-9"),
    (".0093995", ".000185", ".000012", "4e-11"),
    (".0093996", ".000185", ".000002", "6e-12"),
]

BIT_SETTINGS = [
    (".0094", ".012", ".004", "1e-8", ".001"),
    (".0095", ".014", ".0015", "5e-9", ".0002"),
    (".00952", ".0145", ".0001", "3e-10", ".00002"),
]


def check():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    tube()
    for time, shift, slack, clock in SETTINGS:
        t = R(time)
        ell = t / 2
        leaves, depth, least = partition(".0214", shift, slack, t)
        threshold = z0 / norm(ell) + R(shift) * h
        decimal = threshold.str(22, radius=False)
        cost = (U + R("2.002") * (t + ell + R(clock))) * R(clock) / norm(ell)
        assert cost + abs(threshold - R(decimal)) < h * R(slack)
        print("Safe", time, leaves, depth, least.str(7), decimal)
    for time, shift, slack, clock, bit in BIT_SETTINGS:
        t = R(time)
        ell = t / 2
        leaves, depth, least = partition(".0214", shift, slack, t, bit)
        cost = (U + R("2.002") * (t + ell + R(clock))) * R(clock) / norm(ell)
        assert cost + R("1e-16") < h * R(slack)
        print("One bit", time, leaves, depth, least.str(7))
    start = ".0094"
    for a, b, left, right, count in WINDOWS:
        assert a == start
        start = b
        interval = R(a).union(R(b))
        sep = opposing(interval, R(left).union(R(right)), count)[0]
        dl = opposing(interval, R(left), count)[1]
        dr = opposing(interval, R(right), count)[1]
        assert abs(sep) < R(".25") and dl < 0 < dr
        print("Ambiguous", a, b, *(z.str(9) for z in (abs(sep).upper(), dl.upper(), dr.lower())))
    assert start == ".011491"


if __name__ == "__main__":
    check()
