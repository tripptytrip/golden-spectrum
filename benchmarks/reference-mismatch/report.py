"""Read the archived results, check counts and rebuild the offline illustration."""

import argparse
import json
from collections import Counter

import numpy as np

from wider import DATA, HERE, METHODS, TESTS, read_rows, tables


def report():
    primary = list(tables())
    pooled = {tag: read_rows(DATA / f"{tag}-pooled.csv") for tag in ("standard", "wide")}
    valid = []
    print("Policies", Counter(p["policy"] for _, _, p, _ in primary))
    for tag, j, p, q in primary:
        x = pooled[tag][j]
        assert all(p[key] == x[key] for key in ("centre", "radius", "periods", "policy"))
        if p["policy"] != 1:
            continue
        valid.append((tag, j, p, q, x))
        assert not p["capped"]
        assert abs(p["limit"] - 1e6 * p["initial"] / p["slope"]) < 1e-7
        assert abs(p["edge_linear"]) < 1e-10
        assert abs(p["limit"] - p["edge_ppm"]) < 1e-8
        for name in TESTS:
            assert x[name + "_margin"] <= q[name + "_margin"] + 2e-11
    assert len(primary) == 1536 and len(valid) == 681
    counts = []
    for name in TESTS:
        key = name + "_margin"
        a = sum(q[key] > 0 for _, _, p, q, x in valid)
        b = sum(x[key] > 0 for _, _, p, q, x in valid)
        print(name, "primary", a, "pooled", b)
        counts.append(b)
        if name in METHODS:
            print(
                "predicted,primary,pooled",
                Counter((p[name + "_min"] > 0, q[key] > 0, x[key] > 0) for _, _, p, q, x in valid),
            )
    assert counts == [679, 679, 341, 1, 112, 115, 116]
    assert sum(x["shared_margin"] <= 0 and x["half_margin"] <= 0 for *_, x in valid) == 2
    for key in sorted({(t, p["radius"]) for t, _, p, _, _ in valid}):
        v = [p["limit"] for t, _, p, _, _ in valid if (t, p["radius"]) == key]
        print(key, len(v), "median ppm", np.median(v))
    groups = {}
    for t, _, p, _, _ in valid:
        if t == "standard":
            groups.setdefault((p["centre"], p["periods"]), {})[p["radius"]] = p["limit"]
    paired = [q[0.002] / q[0.00001] for q in groups.values() if len(q) == 3]
    print(len(paired), "triples, median ratio", np.median(paired))
    print("reference changed", sum(p["fixed_ref"] != p["choose_ref"] for _, _, p, _, _ in valid))
    print(
        "pooled patterns",
        Counter(tuple(x[t + "_margin"] > 0 for t in METHODS) for _, _, _, _, x in valid),
    )
    scaling = read_rows(DATA / "scaling.csv")
    flights = sorted({q["e"] for q in scaling})
    view = [
        [
            flights.index(q["e"]),
            q["n"],
            q["mode"],
            q["ratio_T"],
            q["ratio_R"],
            q["coefficient"],
            q["z"],
            q["v"],
        ]
        for q in scaling
    ]
    assert len({tuple(r[:3]) for r in view}) == 36
    print(
        "Max 2048 contact error",
        max(abs(v - 1) for row in view if row[1:3] == [2048, 0] for v in row[3:5]),
    )
    assert all(max(row[3:5]) < 1 for row in view if row[2] == 2)
    return (
        (HERE / "view.html.in")
        .read_text()
        .replace("__ROWS__", json.dumps(view))
        .replace("__COUNTS__", json.dumps(counts[:4]))
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    path = HERE / "explore.html"
    if cli.parse_args().write:
        path.write_text(report())
    else:
        assert path.read_text() == report()
