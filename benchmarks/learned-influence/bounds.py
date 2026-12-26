"""Rational envelopes for any number of inputs, levels and purchased colours."""

import json
from fractions import Fraction as F

import numpy as np

import routes
from certificate import form, mean, spline
from game import ROOT
from score import bids, exact, groups, params, read, study, table


def target(mode, p):
    return 2 * min(p, 1 - p) if mode == "one" else 4 * p * (1 - p)


def envelope(mode, rows):
    fs = [form(r) for r in rows]
    assert all((a, b) == (1, 0) for a, b, _ in fs)
    assert all(np.all((np.array(r["logits"]) > 0) == [True, False]) for r in rows)
    v = [mean(z) for z in zip(*(v for _, _, v in fs), strict=True)]
    n = len(v) - 1
    assert n == 12
    # Error is linear or convex quadratic on each knot interval.
    # Check endpoints and all interior stationary points of the signed error.
    pts = {F(k, n) for k in range(n + 1)}
    if mode == "two":
        for j in range(n):
            slope = n * (v[j + 1] - v[j])
            x = (4 - slope) / 8
            if F(j, n) < x < F(j + 1, n):
                pts.add(x)

    def error(x):
        return abs(spline(v, x) - target(mode, x))

    z = max(sorted(pts), key=error)
    prices = [spline(v, F(k, 4)) for k in range(5)]
    e4 = max(error(F(k, 4)) for k in range(5))
    return dict(
        curve=[str(a) for a in v],
        tested=len(pts),
        where=str(z),
        worst=str(error(z)),
        max_all=float(error(z)),
        prices=list(map(float, prices)),
        worst_four=str(e4),
        max_four=float(e4),
    )


def spot(mode, rows):
    # Run the numeric model itself on unfamiliar square grids. Offers may
    # include more than one button. The hard attention reduces to pooling.
    rng = np.random.default_rng(710)
    measures = []
    for r, s, t in [(2, 3, 5), (3, 5, 7), (6, 11, 13), (17, 19, 7), (37, 4, 9)]:
        x = (rng.random((128, r, s, t)) < rng.random((128, 1, s, 1))).astype(float)
        for offer in [[1, 0, 0], [0, 1, 0], [1, 0, 1], [0, 1, 1], [1, 1, 1]]:
            axes = tuple(i + 1 for i, f in enumerate(offer) if f)
            p = x.mean(axis=axes).reshape(len(x), -1)
            ref = (2 * np.minimum(p, 1 - p) if mode == "one" else 4 * p * (1 - p)).mean(axis=1)
            pred = []
            for row in rows:
                g, v, slopes = params(row)
                # Same discrete gate as trained. Changes only the table shape.
                from discrete import pool
                from learn import weights

                z = weights(v, pool(x, offer, g))[0] @ v
                pred.append(
                    (2 if mode == "one" else 4) * (z[:, 1] - z[:, 0]) / (slopes[0] - slopes[1])
                )
            e = abs(np.mean(pred, 0) - ref)
            measures.append(
                dict(sizes=[r, s, t], offer=offer, total=len(x), max_error=float(e.max()))
            )
    return measures


def certify(fits):
    out = {}
    probe = table()[[4679, 4679, 4420, 4420]][None]
    for mode, kind, rows in groups(fits):
        assert kind == "discrete"
        cert = envelope(mode, rows)
        checks = spot(mode, rows)
        assert all(c["max_error"] <= cert["max_all"] + 1e-12 for c in checks)
        r = np.array([bids(params(x), mode, probe)[0] for x in rows])
        y = exact(probe, mode)[0]
        out[mode] = dict(
            mean=cert,
            parts=[envelope(mode, [row]) for row in rows],
            checks=checks,
            reversal=dict(
                average=r.mean(axis=0).tolist(),
                scores=r.tolist(),
                correct=int((r.argmax(1) == y.argmax()).sum()),
            ),
        )
    return out


def suite(fits, new, jobs=8):
    return dict(
        envelopes=certify(fits), all_rules=study(fits), routes=routes.suite(fits, new, jobs)
    )


def describe(out):
    for mode, s in out["envelopes"].items():
        z = s["mean"]
        print(
            mode,
            z["prices"],
            z["max_four"],
            z["max_all"],
            z["where"],
            s["reversal"]["correct"],
            s["reversal"]["average"],
        )
        a = out["all_rules"][f"discrete-{mode}-mean"]
        print("Two-button metrics", a)
    routes.summary(out["routes"])


if __name__ == "__main__":
    out = suite(read("discrete"), read("predictors"))
    describe(out)
    (ROOT / "data" / "bounds.json").write_text(json.dumps(out, indent=1) + "\n")
