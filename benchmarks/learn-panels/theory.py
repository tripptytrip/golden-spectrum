"""Exact arithmetic for unrestricted designs, fitted weights and small-instance audits."""

import json
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RATES = (F(1, 4), F(1, 2), F(3, 4))
SIZES = (8, 10, 12, 14, 15, 16, 17, 32, 50, 100, 101, 256, 1000, 10000)


def read(name):
    return json.loads((DATA / (name + ".json")).read_text())


def write(name, obj):
    (DATA / (name + ".json")).write_text(json.dumps(obj, indent=1, allow_nan=False) + "\n")


def score(n, a, b, overlap, p):
    u, v = n - a, n - b
    z = n - a - b + overlap
    assert min(a, b) >= overlap >= 0 and z >= 0
    D = n * (n - 1)
    e = F(3 * D - u * (u - 1) - v * (v - 1) - z * (z - 1), 4 * D)
    o = 1 - F(u * v + (n - 2) * z, 2 * D)
    hit = p * e + (1 - p) * o
    return hit, hit - F(a + b, 3 * n)


def optimum(n, p):
    a = n if p < F(1, 2) else n // 2
    return score(n, a, n - a, 0, p)


def audit(n):
    # Check all four equally weighted flip patterns of both types on each pair.
    pairs = [(1 << i, 1 << j) for i, j in combinations(range(n), 2)]
    cache = {}
    winners = [0] * len(RATES)
    for x in range(1 << n):
        for y in range(1 << n):
            e = o = 0
            for i, j in pairs:
                s = int(bool(x & i)) + int(bool(x & j))
                t = int(bool(y & i)) + int(bool(y & j))
                e += int(s > 0) + int(t > 0) + int(s + t > 0)
                o += 4 - (2 - s) * (2 - t)
            key = x.bit_count(), y.bit_count(), (x & y).bit_count()
            if key not in cache:
                a, b, r = key
                de = score(n, a, b, r, F(1))[0] * (4 * len(pairs))
                do = score(n, a, b, r, F(0))[0] * (4 * len(pairs))
                flags = []
                for p in RATES:
                    val = score(n, a, b, r, p)[1]
                    target = optimum(n, p)[1]
                    assert val <= target
                    good = (
                        a + b == n
                        and r == 0
                        and (p == F(1, 2) or (abs(a - b) <= 1 if p > F(1, 2) else min(a, b) == 0))
                    )
                    assert good == (val == target)
                    flags.append(good)
                cache[key] = (int(de), int(do), flags)
                assert de == int(de) and do == int(do)
            de, do, flags = cache[key]
            assert (e, o) == (de, do)
            for k, flag in enumerate(flags):
                winners[k] += flag
    return dict(n=n, masks=4**n, classes=len(cache), winners=winners)


def scaled(fit):
    a, b, c, d = fit["weights"]
    s = max(F(v).denominator for v in b + d + sum(a, []) + sum(c, []))

    def conv(x):
        y = F(x) * s
        assert y.denominator == 1
        return int(y)

    return (
        s,
        [
            (list(map(conv, w)), conv(u), list(map(conv, v)))
            for w, u, v in zip(zip(*a, strict=True), b, c, strict=True)
        ],
        list(map(conv, d)),
    )


def bounds(fit, symmetric):
    s, units, bias = scaled(fit)
    # Lower bounds for the average single logit versus skip and repeat.
    gaps = [(bias[1] + bias[2] - 2 * bias[k]) * s for k in (0, 3)]
    lower = upper = 0
    for (x, y), t, c in units:
        lo = t + min(x, y, 0)
        hi = t + max(x, y, 0)
        for i, k in enumerate((0, 3)):
            z = c[1] + c[2] - 2 * c[k]
            gaps[i] += min(z * max(0, lo), z * max(0, hi))
        direction = (x - y) * (c[2] - c[1])
        if lo >= 0:
            lower += direction
            upper += direction
        elif hi > 0:
            lower += min(0, direction)
            upper += max(0, direction)
    denom = 2 * s * s
    assert min(gaps) > 0
    label = "unspecified"
    if symmetric:
        assert lower > 0 or upper < 0
        label = "balance" if lower > 0 else "concentrate"
    return dict(
        seed=fit["seed"],
        choice=label,
        skip=str(F(gaps[0], denom)),
        repeat=str(F(gaps[1], denom)),
        lower=str(F(lower, denom)) if symmetric else None,
        upper=str(F(upper, denom)) if symmetric else None,
    )


def reverse(k):
    return k // 8 + (k % 8) * 8


def reader_table(f):
    s, units, bias = scaled(f)

    def z(k):
        return bias[0] * s + sum(
            c[0] * max(0, t + sum(a for j, a in enumerate(w) if k & (1 << j))) for w, t, c in units
        )

    # Per panel: absent clear, read clear, absent when another hit, read clear when
    # another hit, read hit. This includes every local history before a double.
    keys = [i + 8 * j for i in (0, 1, 4, 5, 7) for j in (0, 1, 4, 5, 7)]
    values = {str(k): str(F(z(k) + z(reverse(k)), 2 * s * s)) for k in keys}
    assert all(F(v) for v in values.values())
    return dict(seed=f["seed"], logits=values)


def flat():
    rows = []
    for method in ("scramble", "credit", "matched", "replication"):
        for f in read(method):
            n = f["n"]
            assert sorted(f["wiring"]) == list(range(2 * n)) and len(f["logits"]) == 2 * n
            bits = [f["logits"][i] > 0 for i in f["wiring"]]
            a, b = sum(bits[:n]), sum(bits[n:])
            r = sum(x and y for x, y in zip(bits[:n], bits[n:], strict=True))
            z = n - a - b + r
            hit, val = score(n, a, b, r, RATES[-1])
            rows.append(
                dict(
                    method=f["method"] + "_fresh" if method == "replication" else method,
                    n=n,
                    steps=f.get("step", 1500),
                    seed=f["seed"],
                    a=a,
                    b=b,
                    repeats=r,
                    omitted=z,
                    complement=z + r == 0,
                    optimal=val == optimum(n, RATES[-1])[1],
                    hit=str(hit),
                    net=str(val),
                )
            )
    return rows


def certificate():
    obj = read("pilots")["runs"]
    return dict(
        bounds={key: [bounds(f, g["symmetric"]) for f in g["fits"]] for key, g in obj.items()},
        readers=[reader_table(f) for f in read("reader")["fits"]],
        flat=flat(),
        audit=[audit(n) for n in range(3, 9)],
    )


if __name__ == "__main__":
    obj = certificate()
    write("certificate", obj)
    for g in ("scramble", "credit", "matched", "credit_fresh", "matched_fresh"):
        for n, s in ((8, 1500), (12, 1500), (16, 1500), (100, 1500), (100, 15000)):
            rr = [f for f in obj["flat"] if (f["method"], f["n"], f["steps"]) == (g, n, s)]
            if rr:
                print(
                    g,
                    n,
                    s,
                    *[
                        sum(x[k] for x in rr)
                        for k in ("complement", "optimal", "repeats", "omitted")
                    ],
                    float(sum(F(x["net"]) for x in rr) / len(rr)),
                )
    print(obj["audit"])
