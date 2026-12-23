"""Recount decisions from the archives using only Python's standard library."""

import csv
import gzip
import hashlib
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
LAWS = ("power", "exponential", "exponential_area")


def read(stem):
    return json.loads((DATA / (stem + ".json")).read_text())


def records(stem):
    path = DATA / (stem + ".csv.gz")
    with gzip.open(path, "rt", newline="") as file:
        return list(csv.DictReader(file))


def close(x, y):
    assert math.isclose(x, y, abs_tol=1e-10, rel_tol=1e-11), (x, y)


def group(rows, key="split"):
    groups = defaultdict(list)
    for r in rows:
        groups[r[key]].append(r)
    return groups


def check_files():
    for name in (
        "frozen.sha256",
        "followup.sha256",
        "relation.sha256",
        "gate.sha256",
        "evidence.sha256",
    ):
        for line in (ROOT / name).read_text().splitlines():
            expected, path = line.split()
            assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path
    params = read("model")
    center, scale, *weights = params["weights"]
    assert (len(center), *(len(b) for b in weights[1::2])) == (25, 48, 24, 1)
    size = sum((len(w) + 1) * len(b) for w, b in zip(weights[::2], weights[1::2], strict=True))
    info = read("fit")
    assert size == info["parameters"] == 2449
    history = info["validation_log_loss"]
    assert history.index(min(history)) + 1 == info["epoch"] == 34
    for key, cut in params["thresholds"].items():
        vals = [v for s, v in info["calibration"].items() if s.startswith(key + "-")]
        assert len(vals) == 2 and cut == list(map(max, zip(*vals, strict=True)))
    identity = read("identities")
    assert identity["twins"] == 6000 and identity["common_alarms"] == 29
    assert len(identity["forward"]) == 4
    for ex in identity["forward"]:
        z = [max(-8, min(8, (v - m) / s)) for v, m, s in zip(ex["x"], center, scale, strict=True)]
        for layer in range(3):
            mat, bias = weights[2 * layer : 2 * layer + 2]
            z = [
                offset + math.fsum(a * b for a, b in zip(col, z, strict=True))
                for col, offset in zip(zip(*mat, strict=True), bias, strict=True)
            ]
            if layer < 2:
                z = [max(0, v) for v in z]
        close(z[0], ex["logit"])
        assert (z[0] > params["thresholds"][f"{ex['k']}-{ex['j']}"][0]) == ex["alarm"]


def verify_decisions():
    saved = read("summary")
    sets = group(records("decisions"))
    assert [len(sets[k]) for k in ("present", "missing", "novel", "near", "bend")] == [
        6000,
        3000,
        2880,
        1200,
        720,
    ]
    for split, rows in sets.items():
        report = saved[split]
        assert len(rows) == report["n"]
        for method, stats in report["stats"].items():
            counts = dict.fromkeys(stats, 0)
            errors = []
            for i, r in enumerate(rows):
                assert int(r["id"]) == i
                refs = (r["two"], r["three"])
                assert r["native"] == "".join(str(int(x == "none fits")) for x in refs)
                b = r.get(method, "00")
                assert b in ("00", "01", "10", "11")
                counts["either_look"] += int("1" in b)
                counts["first"] += int(b[0])
                ix = int(b[0] == "0" and refs[0] not in LAWS)
                n = int(r["n"])
                counts["extra_settings"] += ix
                counts["runs"] += n * (9 + ix)
                if b[ix] == "1":
                    counts["widen"] += 1
                    counts["confirmation_runs"] += n
                    name = "widen"
                elif refs[ix] not in LAWS:
                    counts["abstain"] += 1
                    name = "abstain"
                else:
                    name = refs[ix]
                    counts[
                        "correct_names" if LAWS.index(name) == float(r["truth"]) else "wrong_names"
                    ] += 1
                if method == "network":
                    assert r["action"] == name and int(r["network_look"]) == 2 + ix
                    assert bool(r["old_log"]) == (name == "widen")
                    if name == "widen":
                        errors.append(
                            [abs(float(r[v]) - float(r["check_log"])) for v in ("old_log", "new_log")]
                        )
            assert counts == stats, (method, counts, stats)
            if method == "network":
                repair = report["repair"][method]
                assert repair["n"] == len(errors)
                assert repair["improved"] == sum(a > b for a, b in errors)
                assert repair["worsened"] == sum(a < b for a, b in errors)
                for field, col in zip(("old", "new"), zip(*errors, strict=True), strict=True):
                    close(statistics.median(col), repair[field + "_median"])
                    close(statistics.fmean(col), repair[field + "_mean"])
        for other, views in report["contrasts"].items():
            pop = [int("1" in r["network"]) - int("1" in r[other]) for r in rows]
            comparison = views["either_look"]
            assert (
                pop.count(1) == comparison["network_only"] and pop.count(-1) == comparison["other_only"]
            )
            close(statistics.fmean(pop) * 100, comparison["difference_pp"])
        for key, stats in report["first_verdict"].items():
            pop = [r for r in rows if (r["two"] in LAWS if key == "named" else r["two"] == key)]
            assert stats == dict(
                n=len(pop),
                initial=sum(int(r["network"][0]) for r in pop),
                adaptive=sum(r["action"] == "widen" for r in pop),
            )


def verify_additional():
    additional = read("additional")
    for doc in (additional, read("gate")):
        for key, cut in doc["cutoffs"].items():
            values = [v for k, v in doc["by_truth"].items() if k.startswith(key + "-")]
            assert len(values) == 2
            if isinstance(cut[0], list):
                assert cut == [
                    list(map(max, zip(*xs, strict=True))) for xs in zip(*values, strict=True)
                ]
            else:
                assert cut == list(map(max, zip(*values, strict=True)))
    saved = additional["results"]
    sets = group(records("additional"))
    assert [len(sets[k]) for k in ("present", "missing", "novel", "bend")] == [4800, 2400, 3600, 720]
    for name, rows in sets.items():
        for i, r in enumerate(rows):
            assert i == int(r["id"])
            for label, key in (("hybrid", "network"), ("direct", "third")):
                for ix in (0, 1):
                    if_half = r[key + "_half"][ix] == "1" or r["gain_half"][ix] == "1"
                    assert (r[label][ix] == "1") == if_half
            for key in ("network", "gain", "third"):
                assert all(a >= b for a, b in zip(r[key], r[key + "_half"], strict=True))
        for other, comparison in saved[name]["hybrid_minus"].items():
            diff = [int("1" in r["hybrid"]) - int("1" in r[other]) for r in rows]
            assert (
                diff.count(1) == comparison["hybrid_only"]
                and diff.count(-1) == comparison["other_only"]
            )
            close(statistics.fmean(diff) * 100, comparison["difference_pp"])
        for method, stats in saved[name]["stats"].items():
            fired = [r for r in rows if "1" in r[method]]
            assert stats["either"] == len(fired)
            assert stats["first"] == sum(int(r[method][0]) for r in rows)
            diff = []
            for r in fired:
                ix = str(r[method].index("1") + 2)
                y = float(r["check_log"])
                diff.append(abs(float(r["old" + ix]) - y) - abs(float(r["new" + ix]) - y))
            assert stats["improved"] == sum(d > 0 for d in diff)
            assert stats["worsened"] == sum(d < 0 for d in diff)


def triples(name):
    groups = defaultdict(dict)
    rows = records(name)
    for r in rows:
        key = tuple(int(r[k]) for k in ("pair", "regime", "beta", "id"))
        groups[key][r["sign"]] = r
    assert len(rows) == 7200 and len(groups) == 2400
    for key, g in groups.items():
        assert set(g) == {"plain", "minus", "plus"}
        for k, sign in (("minus", -1), ("plus", 1)):
            close(float(g[k]["check"]) - float(g["plain"]["check"]), sign * 0.5 * 2 ** key[2])
    return rows, list(groups.values())


def loss(r, name):
    return abs(float(r[name]) - float(r["check"]))


def verify_worked_example():
    """Check the three rows in doubling.md separately from the simulation."""

    def odd_part(n):
        while n % 2 == 0:
            n //= 2
        return n

    original = [8, 10, 12, 16, 20, 24, 32, 64, 128, 96]
    assert {odd_part(n) for n in original} == {1, 3, 5}
    assert odd_part(88) == odd_part(176) == 11

    def reading(x, sign):
        t = math.log2(x / 88)
        window = max(0, 1 - ((t - round(t)) / 0.1) ** 2) ** 2
        return 3 + x / 32 + sign * 0.5 * (x / 88) * window

    for sign in (-1, 0, 1):
        for x in original:
            close(reading(x, sign), 3 + x / 32)
        for x in original + [11, 22, 44, 88, 176]:
            close(reading(2 * x, sign), 2 * reading(x, sign) - 3)
        close(reading(88, sign), 5.75 + sign / 2)
        close(reading(176, sign), 8.5 + sign)


def verify_target():
    _, sets = triples("target")
    for g in sets:
        for name in ("alarm", "pair96", "free96"):
            assert len({r[name] for r in g.values()}) == 1
    saved = read("target")
    for regime in ("all", "4", "20"):
        pop = [g for g in sets if regime == "all" or g["plain"]["n"] == regime]
        stats = saved["all"] if regime == "all" else saved["n"][regime]
        assert stats["n"] == len(pop) and sum(int(g["plain"]["alarm"]) for g in pop) == stats["alarms"]
        for label, signs in (("plain", ("plain",)), ("hidden", ("minus", "plus"))):

            def errors(name, signs=signs, pop=pop):
                return [statistics.fmean(loss(g[s], name) for s in signs) for g in pop]

            reference = errors("doubled")
            for name, summary in stats[label].items():
                err = errors(name)
                close(statistics.fmean(err), summary["mae"])
                assert (
                    sum(x > y for x, y in zip(err, reference, strict=True))
                    == summary["better_by_doubling"]
                )


def verify_gate():
    rows, _ = triples("gate")
    saved = read("gate")
    for r in rows:
        cut = saved["cutoffs"][r["pair"] + "-" + r["regime"]]
        assert (float(r["logit"]) > cut[0]) == (r["network"] == "1")
        assert (float(r["error"]) > cut[1]) == (r["surprise"] == "1")
    for n, results in saved["results"].items():
        for name, stats in results.items():
            pop = [
                r
                for r in rows
                if (r["n"] == n or n == "all") and (r["sign"] == "plain") == (name == "plain")
            ]
            assert len(pop) == stats["n"]
            for v in ("base", "direct"):
                close(statistics.fmean(loss(r, v) for r in pop), stats[v])
            for v in ("network", "surprise"):
                assert sum(int(r[v]) for r in pop) == stats[v]["n"]
                close(
                    statistics.fmean(loss(r, "direct" if int(r[v]) else "base") for r in pop),
                    stats[v]["mae"],
                )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    check_files()
    verify_decisions()
    verify_additional()
    verify_worked_example()
    verify_target()
    verify_gate()
    print(
        "Verified four neural scores, 13,800 main cases, 11,520 additional cases and two sets of 2,400 triples."
    )
