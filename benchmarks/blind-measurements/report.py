"""Aggregate actual decisions. Uncertainty comparisons use paired episodes within family."""

import csv
import gzip
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
METHODS = ("uniform", "joint", "pair", "individual", "frequency", "compatible")
FAMILIES = ("one", "leak", "three", "hub", "matching", "uniform", "four", "all")


def read(name):
    with gzip.open(DATA / (name + ".csv.gz"), "rt") as f:
        yield from csv.DictReader(f)


def contrast(left, right):
    diffs = [x - y for x, y in zip(left, right, strict=True)]
    n = len(diffs)
    mean = sum(diffs) / n
    se = math.sqrt(sum((d - mean) ** 2 for d in diffs) / ((n - 1) * n))
    return dict(mean=mean, se=se)


def closed():
    g = defaultdict(dict)
    for r in read("closed"):
        key = r["family"], int(r["parity"]), r["method"]
        obs = int(r["panels"])
        cost, hit, err = obs, int(r["witness"]), int(r["parity"] != r["verdict"])
        sub = g[key]
        idx = int(r["id"])
        assert idx not in sub and 1 <= cost <= 29
        assert len(r["picks"].split()) == (min(9, obs - 1) if key[2] != "uniform" else 0)
        assert not (hit and key[1])
        assert hit or obs == 29 or obs == 21 + int(r["singles"])
        assert int(r["verdict"]) == int(not hit and int(r["singles"]) >= 9)
        sub[idx] = cost, hit, err
    assert len(g) == len(METHODS) * len(FAMILIES) * 2
    rows = []
    for f in FAMILIES:
        for y in (0, 1):
            panels = {}
            for m in METHODS:
                a = g[f, y, m]
                assert len(a) == 2048
                panels[m], hit, err = zip(*(a[i] for i in range(2048)), strict=True)
                rows.append(
                    dict(
                        family=f,
                        parity=y,
                        policy=m,
                        n=len(a),
                        panels=sum(panels[m]),
                        bits=sum(panels[m]) * 51,
                        witness=sum(hit),
                        errors=sum(err),
                        mean=sum(panels[m]) / len(a),
                    )
                )
            for r in rows[-len(METHODS) :]:
                for other in ("uniform", "individual"):
                    c = contrast(panels[r["policy"]], panels[other])
                    r["diff_" + other] = c["mean"]
                    r["se_" + other] = c["se"]
    with (DATA / "results.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    totals = {}
    for y in (0, 1):
        print("Parity", y, " ".join(METHODS))
        for fam in FAMILIES:
            group = [r for r in rows if r["family"] == fam and r["parity"] == y]
            print(fam, [round(r["mean"], 4) for r in group], [r["errors"] for r in group])
        totals[y] = {}
        for m in METHODS:
            arm = [r for r in rows if r["parity"] == y and r["policy"] == m]
            t = {k: sum(r[k] for r in arm) for k in ("n", "errors", "witness", "panels", "bits")}
            t["mean"] = t["panels"] / t["n"]
            for other in ("uniform", "individual"):
                t["se_" + other] = math.sqrt(sum(r["se_" + other] ** 2 for r in arm)) / len(arm)
            totals[y][m] = t
    return totals


def common():
    g = defaultdict(dict)
    for r in read("common"):
        key = r["method"] + r["shuffled"]
        g[key][int(r["id"])] = (int(r["pinned_true_links"]), int(r["i"]), int(r["j"]))
    obj = {}
    for k, v in g.items():
        base = g["individual0"]
        assert list(v) == list(base)

        def score(a):
            return [v0 / 2 for row in a.values() for v0 in [(24 / 97, 0.5, 1.0)[row[0]]]]

        sc = score(v)
        obj[k] = dict(
            n=len(sc),
            both=sum(a[0] == 2 for a in v.values()),
            detection=sum(sc) / len(sc),
            against_individual=contrast(sc, score(base)),
            against_shuffle=contrast(sc, score(g[k[:-1] + "1"])),
        )
    assert g["individual0"] == g["individual1"] and g["frequency0"] == g["frequency1"]
    paired = defaultdict(Counter)
    for r in read("paired"):
        paired[r["method"]][r["ties"] + "-" + r["truth_in_tie"]] += 1
    return obj, paired


def main():
    results = closed()
    common_data, paired = common()
    (DATA / "summary.json").write_text(
        json.dumps(dict(totals=results, probe=common_data, matched=paired), indent=2) + "\n"
    )
    for k, v in results[0].items():
        print(k, v)


if __name__ == "__main__":
    main()
