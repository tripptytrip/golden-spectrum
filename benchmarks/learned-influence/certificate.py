"""Exact post-training analysis. No gradients or examples from here enter training."""

import json
from fractions import Fraction as F

import numpy as np

from score import ROOT, bids, exact, groups, params, read, scale, table


def mean(g):
    z = list(g)
    return sum(z) / len(z)


def form(row, places=None):
    g, v, s = row["params"]
    a, b = map(F, g)
    if places is not None:
        a = round(a, places)
        b = round(b, places)
    scale_factor = scale(row["mode"]) / (F(s[0]) - F(s[1]))
    assert scale_factor > 0
    curve = [(F(y) - F(x)) * scale_factor for x, y in v]
    return a, b, curve


def spline(curve, x):
    z = x * (len(curve) - 1)
    i = min(int(z), len(curve) - 2)
    assert 0 <= x <= 1
    return curve[i] + (z - i) * (curve[i + 1] - curve[i])


def row_price(network, k):
    _, b, v = network
    p = F(k, 4)
    low = (1 - b) * p
    return p * spline(v, low + b) + (1 - p) * spline(v, low)


def lipschitz(v):
    return (len(v) - 1) * max(abs(x - y) for x, y in zip(v, v[1:]))


TRUE = [F(0), F(3, 4), F(1), F(3, 4), F(0)]


def report(rows, places=None):
    fs = [form(row, places) for row in rows]
    values = [mean(row_price(f, k) for f in fs) for k in range(5)]
    err = max(abs(x - y) for x, y in zip(values, TRUE, strict=True))

    def bound(d):
        return err + mean(lipschitz(v) * (1 - a ** (d - 1)) / 2 for a, _, v in fs)

    return dict(
        matched=sum(a == 1 for a, _, _ in fs),
        total=len(rows),
        pure=all(a == 1 for a, _, _ in fs),
        max_error_single=str(err),
        raw=[str(x) for x in values],
        prices=list(map(float, values)),
        error=float(err),
        bounds={str(d): float(bound(d)) for d in (1, 2, 7, 25, 26)},
    )


def parity(fs, max_active=1000):
    # Round *down* after each multiplication. At stage k each approximation
    # to a power a^k is within k/D since 0 <= a <= 1. A Lipschitz bound
    # covers both price interpolations, even when a knot is crossed.
    D = 10**15
    lower = [F(1)] * len(fs)
    history = []
    for d in range(1, max_active + 1):
        need = []
        idle = []
        radii = []
        for j, (a, b, v) in enumerate(fs):

            def price(z):
                return (spline(v, (1 + z) / 2) + spline(v, (1 - z) / 2)) / 2

            need.append(price(b * lower[j]))
            lower[j] = F(int(D * a * lower[j]), D)
            idle.append(price(lower[j]))
            radii.append(lipschitz(v) * d / (2 * D))
        gap = mean(need) - mean(idle)
        radius = 2 * mean(radii)
        assert abs(gap) > radius
        history.append(
            dict(
                active=d,
                required=float(mean(need)),
                idle=float(mean(idle)),
                gap=float(gap),
                error=float(radius),
            )
        )
        if gap < 0:
            break
    assert history[-1]["gap"] < 0
    return dict(
        first=history[-1]["active"],
        smallest_gap_before=min(r["gap"] for r in history[:-1]),
        points=[
            r
            for r in history
            if r["active"]
            in [1, 5, 10, 25, 50, 100, 200, 300, 400, 500, 600, len(history) - 1, len(history)]
        ],
    )


def reversal(fits):
    # C is the selector, A is the row, B the column in the two displayed grids.
    x = table()[[4679, 4679, 4420, 4420]][None]
    out = dict(slices=x[0, ::2].astype(int).tolist())
    for mode, kind, rows in groups(fits):
        if kind != "gate":
            continue
        p = np.array([bids(params(r), mode, x)[0] for r in rows])
        actual = exact(x, mode)[0]
        assert (p.argmax(axis=1) == actual.argmax()).all()
        out[mode] = dict(exact=actual.tolist(), fits=p.tolist(), average=p.mean(0).tolist())
    assert out["one"]["exact"] == [0.25, 0.625, 0.5] and out["two"]["exact"] == [0.25, 0.625, 0.75]
    return out


def suite(fits, extra):
    group = [r for r in fits if r["kind"] == "gate" and r["mode"] == "two"]
    result = {}
    for name, rows in [("main", group), ("repeat", extra)]:
        result[name] = {
            str(places): dict(mean=report(rows, places), parts=[report([r], places) for r in rows])
            for places in (None, 2, 1)
        }
    result["parity"] = parity([form(row) for row in group])
    result["reversal"] = reversal(fits)
    return result


def describe(out):
    for name in ["main", "repeat"]:
        for label in ("None", "2", "1"):
            x = out[name][label]["mean"]
            print(name, label, x["matched"], x["total"], round(x["error"], 7), x["bounds"])
    print("Parity", out["parity"]["points"][-2:])


if __name__ == "__main__":
    z = suite(read(), read("repeat"))
    describe(z)
    (ROOT / "data" / "certificate.json").write_text(json.dumps(z, indent=1) + "\n")
