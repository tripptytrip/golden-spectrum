"""Read the frozen sensor. Identify its integer matrix and verify its decisions."""

import json

from source import PREVIOUS
from world import DATA, WIRE, wiring

# Imports from the preceding proof. Keep them below the path setup.
# isort: split
import itertools

from bounds import R, U, h, norm
from eccentric import enclose, tube


def selected():
    return json.loads((DATA / "models.json").read_text())["compact"]


def decode(model, wire=WIRE):
    # Independent expansion, at verification only. In raw physical order the first
    # eight coordinates are the two positions then the two velocities.
    idx, sign = wiring(wire)
    roots = []
    for axis in [0, 1]:
        phys = [
            1 if i % 2 == axis and i in (0, 1, 4, 5) else -1 if i % 2 == axis else 0
            for i in range(8)
        ] + [0] * 8
        roots.append([int(phys[i] * s) for i, s in zip(idx, sign)])
    A = model["matrix"]
    assert len(A) == 16 and all(len(row) == 16 for row in A)
    assert all(A[i][j] == sum(v[i] * v[j] for v in roots) for i in range(16) for j in range(16))
    assert model["bias"] == -2 and all(a == 0 for a in model["linear"])
    return roots


def bit_interval(e, phi, noise):
    sn, cs = phi.sin_cos()
    s = 1 - e * cs
    # s^2+2/s-3 in factored form for narrow enclosures.
    score = (s - 1) ** 2 * (s + 2) / s + 2 * e * sn
    # Each of the two sums has four inputs with independent bounded errors.
    radius = 4 * R(2).sqrt() * noise
    error = 2 * (2 + score).sqrt() * radius + radius**2
    return score + (-error).union(error)


def partition(
    t=".0095",
    clock="5e-9",
    noise=".00001",
    slack=".0001",
    band=bit_interval,
    thresholds=None,
    cuts=(0,),
):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    model = selected()
    assert PREVIOUS.is_dir()
    decode(model)
    tube()
    t, dt, noise, slack = map(R, (t, clock, noise, slack))
    assert 0 < t - dt < t + dt < R(".011491")
    # The early acceleration lies in [-2.002,-.999]. Bound v - (t/2) z'' over clock offsets.
    cost = (
        (
            U
            + (R("2.002") * (t + dt) - R(".999") * t / 2).max(
                R("2.002") * t / 2 - R(".999") * (t - dt)
            )
        )
        * dt
        / (h * norm(t / 2))
    )
    cuts = [R(str(v)) for v in cuts]
    shifts = [R(str(q)) for q in (model["thresholds"] if thresholds is None else thresholds)]
    assert len(cuts) == len(shifts) - 1 and all(a < b for a, b in itertools.pairwise(cuts))
    stack = [(R(0), R(".0214"), R(j) / 16, R(j + 1) / 16, 0) for j in range(16)]
    minimum = R(10)
    depth = leaves = uncertain = 0
    while stack:
        a, b, c, d, j = stack.pop()
        e = a.union(b)
        phase = R.pi() * 2 * c.union(d)
        bit = band(e, phase, noise)
        plus, minus = enclose(
            e, phase, 2 if j < 12 else 8 if j < 22 else 32 if j < 26 else 128, time=t
        )
        bounds = []
        for k, q in enumerate(shifts):
            if k < len(cuts) and bit > cuts[k]:
                continue
            if k > 0 and bit < cuts[k - 1]:
                continue
            bounds.append((plus - q).min(minus + q) - cost)
        bound = bounds[0]
        for z in bounds[1:]:
            bound = bound.min(z)
        if bound > slack:
            leaves += 1
            depth = max(depth, j)
            uncertain += int(len(bounds) >= 2)
            minimum = minimum.min(bound.lower())
        elif j >= 30:
            raise ValueError(
                f"unresolved at e={float(a)}, phase={float(R.pi() * 2 * c)}, bound={float(bound.lower())}"
            )
        elif j % 2 == 0:
            mid = (c + d) / 2
            stack.extend(((a, b, c, mid, j + 1), (a, b, mid, d, j + 1)))
        else:
            mid = (a + b) / 2
            stack.extend(((a, mid, c, d, j + 1), (mid, b, c, d, j + 1)))
    print(
        "time",
        float(t),
        "noise",
        float(noise),
        "leaves",
        leaves,
        "both",
        uncertain,
        "depth",
        depth,
        "margin/h",
        minimum.str(9),
    )
    return leaves, uncertain, depth, minimum


if __name__ == "__main__":
    print("Integer expansion", decode(selected()))
    partition()
    partition(".0094", "1e-8")
    for record in json.loads((DATA / "cuts.json").read_text()):
        if record["empirical_min"] <= 0:
            continue
        print("Recalibrated", record["messages"])
        partition(
            str(record["time"]),
            str(record["clock"]),
            thresholds=record["thresholds"],
            cuts=record["cuts"],
            slack="1e-6",
        )
