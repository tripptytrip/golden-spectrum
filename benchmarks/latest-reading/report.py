"""Reconstruct the timing table, limiting diagnostics and offline illustration."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from bounds import R, h, inner, outer, root
from predict import HERE, Flight, cases, read, record, short


def limit(item):
    i, centre = item
    f = Flight(*centre)
    out = []
    for exponent in (8, 14, 24, 32, 40, 48):
        n = 2**exponent
        t, b, rho = short(*centre, n)
        T, S = f.contact(n)
        _y, w = f.calculation(n, T, S)
        out.append(
            {
                "index": i,
                "exponent": exponent,
                "zero": int(centre[1] == 0),
                "estimate": t,
                "contact": f.clock(T),
                "ratio": t / f.clock(T),
                "median": b,
                "switch": f.clock(S) / f.clock(T),
                "tilt": -w[1] / w[0] / f.clock(T),
                "rho": rho,
            }
        )
    return out


def table():
    pairs = list(zip(read("plans.csv"), read("scores.csv"), strict=True))
    assert all(all(p[key] == q[key] for key in ("index", "n", "ok", "factor")) for p, q in pairs)
    assert len(pairs) == 240 and all(p["ok"] for p, _ in pairs)
    print("All", len(pairs), "planned protocols challenged")
    for pilot in [True, False]:
        selected = [(p, q) for p, q in pairs if (p["index"] < 4) == pilot]
        print("Pilot" if pilot else "Fresh")
        early = [q for p, q in selected if q["factor"] == 0.98]
        edge = [q for p, q in selected if q["factor"] == 1.0]
        late = [q for p, q in selected if q["factor"] == 1.02]
        assert all(q["worst"] > 1 and q["arc_slack"] > 0 for q in early)
        assert all(max(q["upper"], q["lower"], q["terminal"]) < 1 for q in late)
        print(len(early), "minimum signed ratio", min(q["worst"] for q in early))
        print(
            len(edge),
            "largest contact discrepancy",
            max(max(abs(q[k] - 1) for k in ("upper", "lower")) for q in edge),
        )
        print(
            len(late),
            "maximum early and terminal half distances",
            max(max(q["upper"], q["lower"]) for q in late),
            max(q["terminal"] for q in late),
        )
        print("Max tail fraction", max(p["tail"] for p, q in selected))
    fresh = [(p, q) for p, q in pairs if p["index"] >= 4]
    for n in (256, 1024, 4096, 16384):
        data = [(p, q) for p, q in fresh if p["n"] == n and p["factor"] == 1.0]
        print(
            n,
            "median absolute time error vs nominal correction",
            np.median([abs(p["short"] / p["time"] - 1) for p, q in data]),
            "largest discrepancy",
            max(abs(q[k] - 1) for p, q in data for k in ("upper", "lower")),
        )
    return [
        [
            int(p["index"]),
            int(p["n"]),
            p["factor"],
            p["time"],
            p["short"],
            p["wz"],
            p["wv"],
            q["upper"],
            q["lower"],
            q["terminal"],
            q["worst"],
        ]
        for p, q in pairs
    ]


def boundary():
    times = []
    for i in range(71):
        e = R(i) * h / 100
        a, b = root(outer, e), root(inner, e)
        start = int(float(a) * 1e8)
        stop = int(float(b) * 1e8) + 1
        assert R(start) / 10**8 < a < b < R(stop) / 10**8
        times.append([start, stop])
    return times


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--jobs", type=int, default=8)
    args = cli.parse_args()
    if not __debug__ or args.jobs < 1:
        cli.error("Use a positive worker count and enable assertions.")
    data = table()
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        rows = [q for part in pool.map(limit, enumerate(cases())) for q in part]
    for zero in (0, 1):
        for e in (14, 32, 48):
            sel = [q for q in rows if q["zero"] == zero and q["exponent"] == e]
            print(
                "zero start",
                zero,
                "exponent",
                e,
                "largest gap in relative time, median switch and tilt",
                max(abs(q["ratio"] - 1) for q in sel),
                np.median([q["switch"] for q in sel]),
                np.median([q["tilt"] for q in sel]),
            )
    record("limits.csv", rows, args.write)
    path = HERE / "explore.html"
    text = (
        (HERE / "view.html.in")
        .read_text()
        .replace("__TIMES__", json.dumps(boundary()))
        .replace("__DATA__", json.dumps(data))
    )
    if args.write:
        path.write_text(text)
    else:
        assert text == path.read_text()


if __name__ == "__main__":
    main()
