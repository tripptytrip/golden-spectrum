"""Tabulate coverage and false assurances. The stored tables suffice."""

import csv
from collections import Counter
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "data"


def tables(tags, ppm):
    def fetch(kind):
        data = []
        for tag in tags:
            with (DATA / f"{tag}-{ppm}-{kind}.csv").open() as f:
                data += list(csv.DictReader(f))
        return {k: np.array([float(q[k]) if q[k] else np.nan for q in data]) for k in data[0]}

    a, b = fetch("plans"), fetch("scores")
    for key in ("centre", "radius", "periods", "ppm", "start"):
        assert np.array_equal(a[key], b[key])
    return a, b


def results(tags, ppm):
    a, b = tables(tags, ppm)
    e = b["survivor"] >= 0
    pos = a["nominal"] > 0
    g = 0.25 * a["nominal"]
    print(
        tags,
        ppm,
        "settings, nominal positive, codes, eligible, named",
        len(g),
        pos.sum(),
        Counter(b["code"].astype(int)),
        e.sum(),
        (e & (b["survivor"] == a["start"])).sum(),
    )

    def passes(name):
        return pos & (a[name] > g)

    def works(name):
        return pos & (b[name] > g)

    for key in (
        "absolute",
        "shifted",
        "unchanged",
        "recenter",
        "common",
        "best_per_model",
        "same_axis",
        "one_independent",
        "one_shared",
        "timed_independent",
        "timed_shared",
    ):
        print(key, int(passes(key).sum()), end="  ")
    print()
    for key in (
        "intrinsic_known",
        "intrinsic_smooth",
        "intrinsic_all",
        "intrinsic_full",
        "parallel_all",
    ):
        print(key, "meet", works(key).sum(), "zero", np.sum(pos & (b[key] == 0)))
    for key in ("five", "control", "raw", "free", "one", "timed"):
        sel = passes(key + "_margin")
        print(
            key,
            "pass,miss known/smooth/all",
            sel.sum(),
            *[np.sum(sel & ~works(key + "_" + k)) for k in ("known", "smooth", "all")],
        )
    five = passes("five_margin")
    print(
        "five misses, corners,interior,periodic,ecc,extra",
        *[
            np.sum(five & ~works("five_" + k))
            for k in ("corner", "interior", "periodic", "ecc", "extra")
        ],
    )
    for key, mult in [("plain", 1), ("guard", 1), ("guard", 1.5)]:
        take = pos & (a[key] >= 0) & (a[key + "_margin"] > mult * g)
        for title, mask in [("all", pos), ("eligible", e)]:
            sub = take & mask
            hit = sub & works(key + "_all")
            print(
                title,
                key,
                mult,
                "declared,zero,one,miss known/interior/extra/smooth/own/time,miss all,of which intrinsic failed,success",
                int(sub.sum()),
                int((sub & (a[key] == 0)).sum()),
                int((sub & (a[key] == 1)).sum()),
                *[
                    int(np.sum(sub & ~works(key + "_" + k)))
                    for k in ("known", "interior", "extra", "smooth", key, "time")
                ],
                int((sub & ~hit).sum()),
                int((sub & ~hit & ~works("intrinsic_all")).sum()),
                int(hit.sum()),
            )
        selected = take & (a[key] == 1)
        ok = selected & works(key + "_all")
        print(
            "verified using one, of which no fixed line feasible across all trials",
            int(ok.sum()),
            int((ok & ~works("intrinsic_full")).sum()),
            "distinct centres with failures",
            len(set(np.where(take & ~works(key + "_all"))[0] // 12)),
        )
    print(
        "median maximum endpoint deviation divided by nominal radius",
        np.median(1 - a["absolute"][pos] / a["nominal"][pos]),
    )
    print(
        "stable endpoint",
        np.sum(a["stable"][pos]),
        "reference is nominal extremum",
        np.sum(a["ref_extreme"][pos]),
    )
    print(
        "median reference motion over radius where primary needs a reference",
        np.median(a["ref_error"][a["plain"] == 1] / a["nominal"][a["plain"] == 1]),
    )
    print("max discrepancy on nominal", np.max(abs(a["nominal"] - b["reference"])))
    print()


if __name__ == "__main__":
    for tags in [("pilot", "stress"), ("new", "wide")]:
        for ppm in (1000, 100):
            results(tags, ppm)
