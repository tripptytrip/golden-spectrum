"""Precompute mismatch predictions or replay challenges on two new panels."""

import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
sys.path.insert(1, str(HERE.parent / "uncertain-gravity"))
import model as m
from design import anchor, plan, ranges, read_rows, record

DELTA = 0.001
FIX = 0.000160
METHODS = ("fixed", "shift", "choose")
TESTS = ("shared", "half", "edge", "beyond", *METHODS)


def panel(tag):
    wide = tag == "wide"
    grid = m.physics.sample(26001248 if wide else 26001247, 64)
    if wide:
        grid[:, 0] *= 0.55 / 0.35
        return grid, np.array([0.02, 0.05, 0.10]), 256, 0.23
    return grid, m.physics.simulate.R, 512, 0.23


def signs(n, start):
    label = np.ones(n)
    label[m.split(n, start)[1]] = -1.0
    return label


def penalty(K, ref):
    shared = np.abs(K - K[ref]).sum(axis=1)
    total = np.abs(K).sum(axis=1)
    # Same-sign magnitudes that were cancelled by taking the difference.
    overlap = np.minimum(np.abs(K), np.abs(K[ref])) * (K * K[ref] > 0)
    extra = overlap.sum(axis=1)
    np.testing.assert_allclose(2 * extra + shared, total + total[ref], atol=1e-11)
    return shared, extra


def boundaries(y, K, start, D):
    # Run the old shared-response kernel on a shifted nominal projection.
    cost = np.abs(K).sum(axis=1) * (0.5 * D)
    temp = y - signs(len(y), start) * cost
    low, high = m.offsets(temp, (DELTA - 0.5 * D) * K, start)
    return low + (temp - y) + cost, high + (temp - y) - cost


def challenge(label, K, i, ref):
    # The sign of each quarter is stored as one bit, earliest first.
    def encode(x):
        return int(((-label[i] * x) >= 0) @ (1 << np.arange(len(x), dtype=np.int64)))

    return encode(K[i] - K[ref]), encode(K[i]), encode(-K[ref])


def forecast(cfg, jobs):
    base = m.simulate(cfg, m.KNOWN, DELTA, 1024, jobs)
    S = m.labels(cfg, base[:, 0], jobs)
    maps = m.blocks(cfg, 1024, jobs)
    out = []
    for index, (key, z, start) in enumerate(zip(m.keys(cfg), base, S, strict=True)):
        M = maps[index // 4, : 4 * key["periods"]]
        p = plan(dict(key), z, M, start, DELTA)
        row = dict(key, start=start, nominal=p["nominal"], policy=p.get("guard", -2))
        out.append(row)
        if row["policy"] != 1:
            continue
        comparison(row, p, z, start, M)
    return out


def comparison(row, p, z, start, M):
    w = np.array([p["nz"], p["nv"]])
    R = p["timed_ref"]
    cut = 2 * p["timed_cut"]
    row.update(nz=w[0], nv=w[1])
    y = z @ w
    K = m.response(M, w)
    sign = signs(len(K), start)
    noise = p["nominal"] * 0.5

    def slack(r, c):
        common, extra = penalty(K, r)
        return sign * (y[0] - y[0, r] - c) - noise - DELTA * common, extra

    a, b = slack(R, cut)
    assert min(a) > 0 and abs(min(a) + noise - 2 * p["timed_shared"]) < 1e-10
    limits = np.divide(a, b, out=np.full(len(a), np.inf), where=b > 0)
    v = int(limits.argmin())
    cap = min(limits[v], 2 * DELTA)
    row.update(limit=cap * 1e6, capped=int(limits[v] >= 2 * DELTA), slope=b[v], initial=a[v])
    lo, hi = m.extremes(z, start, w)
    low, high = ranges(y, lo, hi)
    L, H = boundaries(y[0], K, start, FIX)
    l, h = np.maximum(low, L), np.minimum(high, H)
    shift, best = anchor(l, h, R), anchor(l, h)
    for name, r, c in (
        ("fixed", R, cut),
        ("shift", R, shift.cut * 2),
        ("choose", best.ref, best.cut * 2),
    ):
        a, b = slack(r, c)
        sc = a - b * FIX
        j = int(sc.argmin())
        guard = min(min(sc), np.min(sign * (y - y[:, r, None] - c)) - noise)
        if name != "fixed":
            assert abs(guard - ((h[r] - l[r]) * 0.5 - noise)) < 1e-10
        row.update({name + "_ref": r, name + "_cut": c, name + "_min": guard / noise})

        def save(test, i, D, r=r, a=a, b=b):
            x, y1, z1 = challenge(sign, K, i, r)
            row.update(
                {
                    test + "_i": i,
                    test + "_common": x,
                    test + "_target": y1,
                    test + "_refbits": z1,
                    test + "_ppm": D * 1.0e6,
                    test + "_linear": (a[i] - D * b[i]) / noise,
                }
            )

        save(name, j, FIX)
        if name == "fixed":
            save("shared", int(a.argmin()), 0.0)
            for test, factor in (("half", 0.5), ("edge", 1.0), ("beyond", 1.5)):
                save(test, v, min(cap * factor, 2 * DELTA))
    assert row["choose_min"] + 1e-7 >= row["shift_min"] >= row["fixed_min"] - 1e-7
    assert (row["fixed_min"] > 0) == (row["limit"] > 160)


def decode(p, test):
    length = p["periods"] * 4
    d = p[test + "_ppm"] * 1e-6

    def history(kind):
        return ((int(p[test + "_" + kind]) >> np.arange(length, dtype=np.int64)) & 1) * 2 - 1

    common = (DELTA - 0.5 * d) * history("common")
    target = common + 0.5 * d * history("target")
    ref = common + 0.5 * d * history("refbits")
    assert max(np.max(abs(target)), np.max(abs(ref))) <= DELTA + 1e-18
    assert np.max(abs(target - ref)) <= d + 1e-18
    return target, ref


def method(test):
    return test if test in METHODS else "fixed"


def clear(p, test, z, x):
    name = method(test)
    label = signs(len(z), p["start"])
    w = np.array([p["nz"], p["nv"]])
    signed = label * ((z - x[p[name + "_ref"]]) @ w - p[name + "_cut"])
    return signed / (0.5 * p["nominal"]) - 1.0


def score(cfg, plans, jobs):
    out = [dict(key, policy=p["policy"]) for key, p in zip(m.keys(cfg), plans, strict=True)]
    valid = [j for j, p in enumerate(plans) if p["policy"] == 1]
    for test in TESTS:
        err = np.zeros((2, len(out), 32))
        for j in valid:
            p = plans[j]
            err[:, j, : 4 * p["periods"]] = decode(p, test)
        z = m.histories(cfg, err[0], 2048, jobs)
        x = z if test == "shared" else m.histories(cfg, err[1], 2048, jobs)
        for j in valid:
            p = plans[j]
            values = clear(p, test, z[j], x[j])
            out[j][test + "_margin"] = float(min(values))
            out[j][test + "_worst"] = int(values.argmin())
            out[j][test + "_selected"] = values[p[test + "_i"]]
        print(
            test,
            "positive margins",
            sum(out[j][test + "_margin"] > 0 for j in valid),
            len(valid),
            flush=True,
        )
    return out


def tables():
    for tag in ("standard", "wide"):
        p, s = (read_rows(DATA / f"{tag}-{kind}.csv") for kind in ("plans", "scores"))
        for j, (a, b) in enumerate(zip(p, s, strict=True)):
            assert all(a[key] == b[key] for key in ("centre", "radius", "periods", "policy"))
            yield tag, j, a, b


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase", choices=["plans", "scores"])
    cli.add_argument(
        "--write", action="store_true", help="regenerate instead of comparing to the tables"
    )
    cli.add_argument("--jobs", type=int, default=14)
    args = cli.parse_args()
    if not __debug__ or args.jobs < 1:
        cli.error("Enable assertions and use a positive job count.")
    for tag in ("standard", "wide"):
        cfg = panel(tag)
        if args.phase == "plans":
            rows = forecast(cfg, args.jobs)
        else:
            rows = score(cfg, read_rows(DATA / f"{tag}-plans.csv"), args.jobs)
        record(DATA / f"{tag}-{args.phase}.csv", rows, args.write)
