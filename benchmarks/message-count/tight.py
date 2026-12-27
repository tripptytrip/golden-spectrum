"""A sharper physical check for the small margins left after the first pass."""

import json
from itertools import pairwise

from orbit import DATA, certify

# isort: split
from eccentric import DELTA, E, R, U, W, enclose, h, norm, tube, z0

from moments import integrate


def easy(t, dt, qs):
    """Exclude all except the two closest starts moving towards the dividing height."""
    assert __debug__ and t > dt > 0 and t + dt < R(".011491")
    tube()
    lo, hi = enclose(R(0).union(E), R(0).union(2 * R.pi()), 2, time=t)
    scale = norm(t / 2)
    cost = (U + R("2.002") * (t + dt + t / 2)) * dt / h / scale
    x = R.pi() / 256
    extra = ((3 * x).sin() / x.sin() - 1).min(U * t / h) / scale
    return min(float((lo.min(hi) + extra - cost - abs(q)).lower()) for q in qs)


def narrow(e, phase, t, dt, num):
    # For the remaining two labels the true starting height lies within 1.25 h.
    both = R(-1).union(1)
    height = z0 + both * R("1.25") * h
    velocity = both * U
    end = t + dt
    angle = phase + R(0).union(end) / (1 + both * e)
    radius = (1 - e * angle.cos()) / 2
    speed = 1 / (2 * radius)
    # Refine a global bound on unsigned acceleration using the short time horizon.
    z = z0 + both * W
    for _ in range(2):
        acc = -z / (radius**2 + z**2) ** R("1.5") * (1 + DELTA * both)
        z = height + velocity * end + acc * R(0).union(end**2) / 2
    # v(t') - (t/2) z''(t') for all clock errors, allowing distinct accelerations.
    clock = abs(velocity + (t + both * dt) * acc - t / 2 * acc) * dt
    unit = h * norm(t / 2)
    if num > 2:
        bounds = []
        for side in (1, -1):
            start = z0 + side * h + both * h / 4
            jerk, force = integrate(e, phase, t, speed, start, -side * U, acc, num)
            bounds.append(
                (R(".95") * h - U * t / 2 - DELTA * t * t * force - clock - side * t**3 * jerk)
                / unit
                - R(".25")
            )
        return bounds
    jerk, force = integrate(e, phase, t, speed, height, velocity, acc, num)
    start = (R(".95") * h - U * t / 2 - DELTA * t**2 * force - clock) / unit - R(".25")
    change = t**3 * jerk / unit
    return start - change, start + change


def cover(m, exact=False, noise=".00001", until=None):
    """All possible messages must work for the sensor. One suffices for an exact encoder."""
    if not __debug__:
        raise RuntimeError("Enable assertions")
    certify.decode(certify.selected())
    t, dt = R(m["time"]), R("3e-10")
    if until:
        t = t.union(R(until))
    qs = [R(str(q)) for q in m["thresholds"]]
    cuts = [R(str(k)) for k in m.get("cuts", [])]
    assert exact or (len(qs) == 1 + len(cuts) and all(a < b for a, b in pairwise(cuts)))
    easy_limit = easy(t, dt, qs)
    assert easy_limit > 0.1
    levels = [(26, 2), (35, 4), (42, 8), (49, 16)]
    stack = [(R(0), E, R(j) / 16, R(j + 1) / 16, 0) for j in range(16)]
    minimum = R(".1")
    depth = leaves = 0
    uses = [0] * len(qs)
    while stack:
        a, b, c, d, j = stack.pop()
        e, phase = a.union(b), 2 * R.pi() * c.union(d)
        n = next(k for depth_limit, k in levels if j < depth_limit)
        plus, minus = narrow(e, phase, t, dt, n)
        if exact:
            which = range(len(qs))
        else:
            band = certify.bit_interval(e, phase, R(noise))
            first = sum(band > v for v in cuts)
            last = len(cuts) - sum(band < v for v in cuts)
            which = range(first, last + 1)
        bounds = [(plus - qs[k]).min(minus + qs[k]).lower() for k in which]
        best = max if exact else min
        bound = best(bounds)
        if bound > R("1e-9"):
            leaves += 1
            minimum = minimum.min(bound)
            depth = max(depth, j)
            uses[which[bounds.index(bound)]] += 1
        elif j >= 48:
            raise ValueError(f"Unresolved at {float(a)}, {float(2 * R.pi() * c)}, {float(bound)}")
        elif j % 2 == 0:
            mid = (c + d) / 2
            stack.extend([(a, b, c, mid, j + 1), (a, b, mid, d, j + 1)])
        else:
            mid = (a + b) / 2
            stack.extend([(a, mid, c, d, j + 1), (mid, b, c, d, j + 1)])
    return {
        "time": m["time"],
        "exact": exact,
        "messages": len(qs),
        "leaves": leaves,
        "depth": depth,
        "margin": float(minimum.lower()),
        "easy": easy_limit,
        "uses": uses,
    }


def jobs():
    policy = next(
        m for m in json.loads((DATA / "policies.json").read_text()) if m["time"] == ".0095275"
    )
    return [
        (policy, False),
        (json.loads((DATA / "stress.json").read_text()), False),
        *((m, True) for m in json.loads((DATA / "ideal.json").read_text())),
    ]


def one(args):
    m, exact = args
    out = cover(m, exact)
    print(out, flush=True)
    return out


if __name__ == "__main__":
    from multiprocessing import Pool

    with Pool(5) as pool:
        rows = pool.map(one, jobs())
    (DATA / "tight.json").write_text(json.dumps(rows, indent=2) + "\n")
