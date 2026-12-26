"""Summarise reports without rerunning the differential equations."""

import csv
from collections import Counter
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "data"


def table(panel, name):
    with (DATA / f"{panel}-{name}.csv").open() as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(q[k]) for q in rows]) for k in rows[0]}


def compare(x, y, match):
    q = x / y
    err = abs(q - 1)
    return [
        len(x),
        int(match.sum()),
        int(((err <= 0.01) & match).sum()),
        int(((err <= 0.1) & match).sum()),
        *[float(f"{v:.6g}") for v in np.percentile(err * 100, [50, 90, 100])],
    ]


def results(name):
    p = table(name, "halves")
    a = table(name, "reference")
    l = table(name, "lower")["lower"]
    e = a["eligible"] == 1
    y = a["margin"][e]
    print(name, Counter(a["code"]), e.sum(), "directions", set(p["angles"]))
    print("total,phase,within 1%,within 10%, median/90th/max relative error (%)")
    for method in ["projected", "linear", "cubic", "fifth", "hybrid", "six", "ten"]:
        phase = "tangent" if method == "projected" else method
        print(method, compare(p[method][e], y, p[phase + "_phase"][e] == a["phase"][e]))
    x = p["ten"]
    real = a["chosen"]
    for test, sel in [
        ("all", x >= 0),
        ("eligible", e),
        ("unique", p["ten_positive"] == 1),
        ("failed", a["code"] == 1),
    ]:
        print(
            test,
            "views,positive,upper within 1%,over by 10%,false positive,lower >0,bracket 1%",
            int(sel.sum()),
            int(((x > 0) & sel).sum()),
            int((sel & (x > 0) & (np.abs(x - real) <= real * 0.01)).sum()),
            int((sel & (x > real * 1.1)).sum()),
            int((sel & (x > 0) & (real == 0)).sum()),
            int((sel & (l > 0)).sum()),
            int((sel & (l > 0) & (x <= 1.01 * l)).sum()),
        )
    print("max reference change outside bracket", max(0.0, np.max(l - real), np.max(real - x)))
    direct = table(name, "lower")["direct"]
    positive = real > 0
    print(
        "full forecast, positive, status changes, worst relative change among positives",
        int(positive.sum()),
        int(np.sum((direct > 0) != positive)),
        max(abs(direct[positive] / real[positive] - 1)),
    )
    if name != "development":
        screen = table(name, "guard")
        for label, bound in [("16", screen["gap16"]), ("32", screen["gap32"]), ("full", l)]:
            keep = (x > 0) & (bound >= x / 1.01)
            bad = keep & (np.abs(x - real) > real * 0.01)
            pos = keep & positive
            print(
                label,
                "kept,eligible,zeros,misses 1%,misses 10%,max ratio for positive reference, max absolute relative error for positive reference",
                int(keep.sum()),
                int((keep & e).sum()),
                int((keep & ~positive).sum()),
                int(bad.sum()),
                int((keep & (np.abs(x - real) > real * 0.1)).sum()),
                float(max(x[pos] / real[pos])),
                float(max(abs(x[pos] / real[pos] - 1))),
            )
    if name == "fresh":
        for title, t in [
            ("all", e | ~e),
            ("eligible", e),
            ("early", a["code"] == 0),
            ("incomplete", a["code"] == 1),
        ]:
            base = a["tangent"][t]
            opt = a["rotated"][t]
            den = p["projected_best"][t]
            ratio = opt[base > 0] / base[base > 0]
            print(
                title,
                "initially positive,median ratio,more than twice",
                len(ratio),
                np.median(ratio),
                int(np.sum(ratio > 2)),
            )
            print(
                title,
                len(opt),
                "improved,declined,zero before/after,median fraction before and after",
                int((opt > base).sum()),
                int((opt < base).sum()),
                int((base == 0).sum()),
                int((opt == 0).sum()),
                round(np.median(base / den), 5),
                round(np.median(opt / den), 5),
            )
    g = table(name, "layers")
    s = table(name, "parents")
    w = np.repeat(e, len(np.unique(g["h"])))
    for k in ["centre", "radius", "periods", "h"]:
        assert np.array_equal(g[k][w], s[k])
    for field in [*np.unique(s["h"]), 0]:
        sub = (s["h"] == field) if field else np.ones(len(s["h"]), bool)
        yes = (s["phase"] >= 0) & sub
        q = g["phase"][w]
        val = g["estimate"][w]
        right = q[yes] == s["phase"][yes]
        print(
            "h",
            int(field),
            compare(val[yes], s["margin"][yes], right) if yes.any() else "none",
            "extra",
            int(((q >= 0) & sub & ~yes).sum()),
            "interior weaker",
            int((s["outer"][yes] > 1.000001 * s["margin"][yes]).sum()),
        )
    yes = s["phase"] >= 0
    if yes.any():
        print("parabolic", compare(g["parabolic"][w][yes], s["margin"][yes], yes[yes]))
    last = e & (a["last_width"] > 0)
    q = (p["last_width"] == a["last_width"]) & (p["last_phase"] == a["last_phase"])
    print(
        "last",
        compare(p["last"][last], a["last"][last], q[last]) if last.any() else "none",
        "extra",
        int((e & ~last & (p["last_width"] > 0)).sum()),
    )
    if name == "development":
        old = e & (a["centre"] < 128) & (a["last_width"] != 256)
        assert old.sum() == 210
        for key in ["linear", "fifth", "hybrid", "six", "ten"]:
            print(
                "irregular",
                key,
                compare(p[key][old], a["margin"][old], p[key + "_phase"][old] == a["phase"][old]),
            )
        units = np.repeat(old, 8)[w]
        t = units & yes
        print(
            "irregular moves",
            compare(g["estimate"][w][t], s["margin"][t], g["phase"][w][t] == s["phase"][t]),
            "extra",
            int((units & ~yes & (g["phase"][w] >= 0)).sum()),
        )
        t = old & last
        print(
            "irregular final",
            compare(p["last"][t], a["last"][t], q[t]),
            "extra",
            int((old & ~last & (p["last_width"] > 0)).sum()),
        )
    for h in [2, 4, 8, 16, 32, 64]:
        if not np.any(s["h"] == 2 * h):
            continue
        left = s["margin"][s["h"] == h]
        right = s["margin"][s["h"] == 2 * h]
        joint = (left > 0) & (right > 0)
        if joint.any():
            print("halving", h, joint.sum(), round(np.median(left[joint] / right[joint]), 5))


if __name__ == "__main__":
    for name in ["development", "fresh", "wide", "check", "challenge"]:
        results(name)
