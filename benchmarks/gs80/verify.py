"""Standard-library audit of measured actions, outcomes, run costs and four inference examples."""

import csv
import gzip
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE / "data"


def read(name):
    return json.loads((D / name).read_text())


def tally(rows, actions, names, report):
    n = len(rows)
    counts = Counter()
    runs = 0
    for r, buy, name in zip(rows, actions, names, strict=True):
        counts[
            "correct" if r["truth"] == name else "wrong" if name in r["pair"] else "abstained"
        ] += 1
        counts["bought"] += buy
        counts["extra_runs"] += buy * r["n"]
        counts["none_fit"] += name == "none fits"
        counts["fragile"] += name == "fragile"
        runs += r["n"]
    counts["stopped"] = n - counts["bought"]
    counts["heldout_runs"] = 2 * runs + counts["extra_runs"]
    counts["total_runs"] = 7 * runs + counts["heldout_runs"]
    for key in [
        "correct",
        "wrong",
        "abstained",
        "none_fit",
        "fragile",
        "stopped",
        "bought",
        "total_runs",
        "heldout_runs",
        "extra_runs",
    ]:
        assert report[key] == counts[key], (key, report[key], counts[key])
    assert n == report["correct"] + report["wrong"] + report["abstained"]


def verify_records(split, report):
    with gzip.open(D / (split + "-decisions.csv.gz"), "rt") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == report["n"]
    for i, r in enumerate(rows):
        assert int(r["id"]) == i
        r.update(pair=(r["candidate_a"], r["candidate_b"]), n=int(r["runs_per_setting"]))
        assert r["selected"] not in (r["old_1"], r["old_2"])
        assert (r["selected"] != "combine") == (float(r["score_per_run"]) > 0.005)
        if r["selected"] == "combine":
            assert r["readings"] == r["combine"]
        if r["selected"] == r["planner_next"]:
            assert r["readings"] == r["planner"]
    for key in (
        "planner",
        "combine",
        "readings",
        "veto_planner",
        "veto_readings",
        "gate",
        "veto_gate",
        "fixed_128_64",
        "stop_only",
    ):

        def buy(r, key=key):
            if key in ("readings", "veto_readings", "stop_only"):
                return r["selected"] != "combine"
            if key in ("gate", "veto_gate"):
                return r["combine" if key == "gate" else "veto_combine"] not in r["pair"]
            return key in ("planner", "veto_planner")

        tally(rows, [buy(r) for r in rows], [r[key] for r in rows], report["scores"][key])
    eligible = [
        r
        for r in rows
        if r["single_1"] not in r["pair"]
        and r["single_2"] not in r["pair"]
        and r["combine"] == r["truth"]
    ]
    assert len(eligible) == report["joint_only"]["n"]
    assert sum(r["selected"] == "combine" for r in eligible) == report["joint_only"]["stopped"]
    return rows


def net(v, m):
    # Recreate the forward pass without importing network.py or NumPy.
    arcsinh = math.asinh
    a, b = v["model"]
    x = [math.log(t / 32) for t in v["order"]]
    sd = [[math.sqrt(t["cov"][i][i]) for i in range(5)] for t in (a, b)]
    z = [(v["y"][j] - t["mu"][j]) / sd[i][j] for i, t in enumerate([a, b]) for j in (0, 1)]

    def rho(i, j, k):
        corr = v["model"][i]["cov"][j][k] / (sd[i][j] * sd[i][k])
        return math.atanh(min(0.999999, max(-0.999999, corr)))

    def gap(i):
        return arcsinh((a["mu"][i] - b["mu"][i]) / math.hypot(sd[0][i], sd[1][i]))

    shared = [math.log(v["n"]), arcsinh(b["bic"] - a["bic"]), *x[:2], gap(0), gap(1)]
    shared += (
        [arcsinh(w) for w in z] + [arcsinh(abs(w)) for w in z] + [math.log(w) for w in v["se"]]
    )
    for i in (0, 1):
        shared += [math.log(sd[i][0]), math.log(sd[i][1]), rho(i, 0, 1)]
    mu, scale, *weights = m["weights"]

    def gain(j):
        raw = shared + [x[j], gap(j)]
        for i in (0, 1):
            raw.extend([math.log(sd[i][j]), rho(i, j, 0), rho(i, j, 1)])
        y = [
            max(-6, min(6, (value - mean) / s))
            for value, mean, s in zip(raw, mu, scale, strict=True)
        ]
        for layer in (0, 2, 4):
            matrix, bias = weights[layer : layer + 2]
            new = [
                const + sum(z * w for z, w in zip(y, col, strict=True))
                for col, const in zip(zip(*matrix, strict=True), bias, strict=True)
            ]
            y = [max(0, h) for h in new] if layer < 4 else new
        p = [math.exp(h - max(y)) for h in y]
        return (p[1] - p[2]) / sum(p) / v["n"]

    s = [gain(i) for i in (2, 3, 4)]
    j = 1 + s.index(max(s)) if max(s) > m["threshold"] else 0
    return j, max(s)


def main():
    if not __debug__:
        raise SystemExit("Enable assertions")
    for fn in ("frozen.sha256", "followup.sha256"):
        for line in (HERE / fn).read_text().splitlines():
            sha, path = line.split()
            assert hashlib.sha256((HERE / path).read_bytes()).hexdigest() == sha, path
    report = read("summary.json")
    rows = verify_records("test", report["test"])
    for n, asked, count, rescued in (
        (4, True, 825, 143),
        (4, False, 1575, 21),
        (20, True, 275, 56),
        (20, False, 2125, 18),
    ):
        selected = [r for r in rows if r["n"] == n and (r["selected"] != "combine") == asked]
        assert len(selected) == count
        assert sum(r["combine"] != r["truth"] == r["planner"] for r in selected) == rescued
    verify_records("native", report["native"])
    model = read("weights.json")["readings"]
    for item in read("examples.json"):
        r = rows[item["i"]]
        arm, score = net(item["view"], model)
        assert abs(score - float(r["score_per_run"])) < 1e-9
        assert r["readings"] == item["answers"][arm]
        assert r["selected"] == (str(item["view"]["order"][arm + 1]) if arm else "combine")
    with gzip.open(D / "followup.jsonl.gz", "rt") as f:
        follow = [json.loads(s) for s in f]
    assert len(follow) == 4800 and all(i == r["i"] for i, r in enumerate(follow))
    for key, out in read("followup-summary.json")["scores"].items():
        selections = [r["runs"][key] for r in follow]
        tally(
            follow, [x is not None for x, name in selections], [name for x, name in selections], out
        )
    print(
        "Verified 4,800 main cases, 288 original-parameter cases, four forward passes and 4,800 follow-up cases."
    )


if __name__ == "__main__":
    main()
