"""Deployment uses only marginal counts and the frozen small models."""

import json
from itertools import accumulate
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FIT = json.loads((DATA / "model.json").read_text())
UNITS = FIT["model"]["units"]
ONE = [FIT["model"]["one"]["unit"]]
ORDER = FIT["order"]["selected"]
RUNNER = sorted(FIT["order"]["scores"], key=FIT["order"]["scores"].get, reverse=True)[1]


def choice(c, p, first, last, o, units=UNITS):
    # Each neuron is affine in the chosen partner, so the two extremes suffice.
    for a, b, f, t, bias in units:
        base = a * c + f * p + t * o + bias
        if base + max((b - f) * first, (b - f) * last) > 0:
            return True
    return False


def layout(n, s, u, order=ORDER):
    lengths = {"C": s, "P": u, "O": n - s - u}
    return "".join(k * lengths[k] for k in order)


def predict(values, roles, units=UNITS):
    c = sum(v for v, r in zip(values, roles, strict=True) if r == "C")
    p = [v for v, r in zip(values, roles, strict=True) if r == "P"]
    return choice(c, sum(p), max(p, default=0), min(p, default=0), sum(values) - c - sum(p), units)


def choose(values, units=UNITS, order=ORDER, mode="all"):
    """Return (pair cost, core size, number of partners) or None."""
    values = sorted(values, reverse=True)
    n = len(values)
    sums = [0, *accumulate(values)]
    assert n >= 2 and values[-1] > 0 and 2 * values[0] <= sums[-1]
    best = None
    for s in range(1, 2 if mode == "star" else n + 1):
        cost = s * (s - 1) // 2
        if best is not None and cost >= best[0]:
            break
        for u in range(int(s == 1), 1 if mode == "clique" else n - s + 1):
            price = cost + s * u
            if best is not None and price >= best[0]:
                break
            end = s + u
            if order == "CPO":
                c, p, start = sums[s], sums[end] - sums[s], s
            elif order == "PCO":
                c, p, start = sums[end] - sums[u], sums[u], 0
            else:
                raise ValueError(order)
            if choice(
                c,
                p,
                values[start] if u else 0,
                values[start + u - 1] if u else 0,
                sums[-1] - c - p,
                units,
            ):
                best = price, s, u
                break
    return best


def request(values, plan, order=ORDER):
    _, s, u = plan
    roles = layout(len(values), s, u, order)
    out = ["O"] * len(values)
    for i, role in zip(
        sorted(range(len(values)), key=values.__getitem__, reverse=True), roles, strict=True
    ):
        out[i] = role
    return "".join(out)
