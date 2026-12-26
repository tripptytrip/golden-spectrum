"""Summarise the archived records using only the Python standard library."""

import csv
from collections import Counter
from pathlib import Path
from statistics import mean, median

DATA = Path(__file__).resolve().parent / "data"


def rows(name):
    with (DATA / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def count(items, key):
    return sum(int(r[key]) for r in items)


def report():
    scores = rows("orders")
    dev = [r for r in scores if r["panel"] == "new"]
    print(
        "Development",
        len(dev),
        "marks",
        count(dev, "marked"),
        "odd",
        count(dev, "odd"),
        "mixed",
        count(dev, "mixed"),
        "counts of matches",
        Counter(int(q["shared"]) for q in dev),
    )
    test = [r for r in scores if r["panel"] == "rotation"]
    primary = [r for r in test if r["n"] == "512" and r["eighth"] == "0"]
    for data in [dev, [r for r in dev if r["perfect"] == "0"], primary]:
        print(
            len(data),
            "profile and cycle",
            [
                (k, count(data, k + "_profile"), count(data, k + "_order"))
                for k in ["axis", "bend", "drift", "both"]
            ],
        )
    print("Rotated cases", len(test), "mixed", count(test, "mixed"))
    for part in ("rotation", "probe"):
        q = [r for r in scores if r["panel"] == part]
        print(
            part,
            len(q),
            "positives",
            count(q, "quarter"),
            "mistakes",
            [
                (k, sum(r[k] != r["quarter"] for r in q))
                for k in ["both_quarter", "four", "eight", "twelve", "fixed"]
            ],
            "eight phase mistakes",
            sum(r["eight_phase"] != r["phase"] for r in q),
        )
    data = rows("rotation")

    def case(r):
        return r["centre"], r["radius"], r["periods"]

    groups = [[q for q in data if q["n"] == str(n)] for n in (128, 256, 512)]
    common = set.intersection(*[{case(r) for r in q} for q in groups])
    print("Common", len(common))
    for group in groups:
        matched = [q for q in group if case(q) in common and int(q["h"]) <= 32]
        err = [abs(float(q["both"]) - int(q["successes"]) / 8) for q in group]
        print(
            group[0]["n"],
            "cells",
            len(group),
            "mean, max error",
            mean(err),
            max(err),
            "matched actual, forecast",
            mean(int(q["successes"]) / 8 for q in matched),
            mean(float(q["both"]) for q in matched),
        )
    for name in ["new", "rotation"]:
        data = [r for r in rows("sparse") if r["panel"] == name]
        wrong = [r for r in data if r["actual"] == "2"]
        full = [r for r in wrong if r["recovered"] == "1"]
        print(
            name,
            len(wrong),
            "certificates",
            len(full),
            Counter(r["step"] for r in full),
            "ratio min and median",
            min(float(r["ratio"]) for r in full),
            median(float(r["ratio"]) for r in full),
            "rank one",
            sum(int(r["rank"]) == 1 for r in full),
        )
        for k in ["64", "128", "256"]:
            print(
                k,
                "cycle, category, false complete, error below order and half margins",
                count(wrong, "order_" + k),
                sum(r["actual"] == r["class_" + k] for r in data),
                sum(r["actual"] == "1" and r["class_" + k] != "1" for r in data),
                *[
                    sum(float(r["error_" + k]) < float(r["radius_" + j]) for r in full)
                    for j in ["order", "half"]
                ],
            )
    route = rows("routing")
    for name in ("probe", "blind", "stress"):
        data = [r for r in route if r["panel"] == name]
        considered = [r for r in data if r["actual"] != "1"]
        print(
            name,
            len(data),
            Counter(r["result"] for r in data),
            "matches, hits, baseline, extra",
            *[count(considered, k) for k in ["truth", "correct", "baseline", "extra"]],
        )
        print(
            "extra references",
            [
                (q["centre"], q["radius"], q["periods"], q["n"], q["guesses"], q["extra"])
                for q in data
                if int(q["extra"])
            ],
        )


if __name__ == "__main__":
    report()
