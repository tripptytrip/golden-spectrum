"""Verify the study with standard Python. --full retrains and replays in a temporary folder."""

import argparse
import csv
import gzip
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from emit import ROOT, source
from report import DATA, FAMILIES, METHODS, read


def load(name):
    return json.loads((DATA / (name + ".json")).read_text())


def audit_fit():
    model = load("model")
    for key, run in model["runs"].items():
        assert run["selected"] == min(range(3), key=lambda j: sum(run["fits"][j]["loss"]))
        for fit in run["fits"]:
            assert min(fit["curve"], key=lambda a: a[1] + a[2]) == [fit["step"], *fit["loss"]]
            a, b, w, c = fit["weights"]
            assert len(a) == (8 if key == "joint" else 6) and len(b) == len(w) == 24 and len(c) == 2
    fit = model["runs"]["joint"]["fits"][model["runs"]["joint"]["selected"]]
    data = load("types")
    assert source() == (ROOT / "lean/Model.lean").read_text()
    for _, (rows, _) in data["patterns"].items():
        for item in rows:
            assert list(exact(fit, item["joint"])) == item["scores"][:2]
    if (ROOT / "explore.html").exists():
        assert fit["weights"] == json.loads(
            (ROOT / "explore.html")
            .read_text()
            .split('id="weights" type="application/json">')[1]
            .split("</script>")[0]
        )
    return fit


def exact(fit, features):
    a, b, c, d = fit["weights"]
    h = [
        max(0, Fraction(bias) + sum(Fraction(z) * v for z, v in zip(col, features, strict=True)))
        for col, bias in zip(zip(*a, strict=True), b, strict=True)
    ]
    return tuple(
        round(10**6 * (Fraction(bias) + sum(Fraction(z) * v for z, v in zip(col, h, strict=True))))
        for col, bias in zip(zip(*c, strict=True), d, strict=True)
    )


def audit_pilot(fit):
    cached = {}

    def check(raw, truth=None):
        panels = [list(map(int, raw[j : j + 100])) for j in range(0, len(raw), 100)]
        columns = list(zip(*panels, strict=True))
        context = [3 * int(2 in p) for p in panels]
        assert all(p.count(0) == 49 and p.count(2) < 2 for p in panels)
        if truth:
            for p in panels:
                if 2 in p:
                    assert sorted(p[u] for u in truth) == [0, 2]
        result = [(-(10**10), 0), (-(10**10), 0)]
        for i, j in combinations(range(100), 2):
            key = tuple(
                sorted(
                    x + (x == 2) + y + (y == 2) + z
                    for x, y, z in zip(columns[i], columns[j], context, strict=True)
                )
            )
            if key not in cached:
                cached[key] = exact(fit, [key.count(z) for z in range(8)])
            for k, s in enumerate(cached[key]):
                old, n = result[k]
                if s >= old:
                    result[k] = (s, 1 if s > old else n + 1)
        return result

    z = list(read("paired"))
    assert len(z) == 98 * 5
    for r in z:
        if r["method"] in ("pair", "joint", "compatible"):
            assert int(r["ties"]) == 1 and (int(r["pick_i"]), int(r["pick_j"])) == (
                0,
                int(r["partner"]),
            )
        if r["method"] == "individual":
            assert r["ties"] == "98" and r["truth_in_tie"] == "1"
    encoded = list(read("histories"))
    assert len(encoded) == 3491
    reference = {(int(r["id"]), r["shuffled"], r["method"]): r for r in read("common")}
    assert len(reference) == 34910
    for j, r in enumerate(encoded):
        observed = r["observations"]
        shuffled = r["shuffled"]
        for p in range(100):
            assert sorted(observed[p::100]) == sorted(shuffled[p::100])
        a, b = int(r["a"]), int(r["b"])
        for m in METHODS[1:]:
            for flag in ("0", "1"):
                entry = reference[int(r["id"]), flag, m]
                assert int(entry["pinned_true_links"]) == len(
                    {a, b} & {int(entry["i"]), int(entry["j"])}
                )
        if j % 307 == 0:
            for flag in ("0", "1"):
                ans = check(observed if flag == "0" else shuffled, (a, b) if flag == "0" else None)
                for m, v in zip(("pair", "joint"), ans, strict=True):
                    rec = reference[int(r["id"]), flag, m]
                    assert (int(rec["score"]), int(rec["ties"])) == v
    print(
        "Checked model, 98 partners, 3,491 matched histories and scores on a systematic sample.",
        flush=True,
    )


def recount():
    rows = list(csv.DictReader((DATA / "results.csv").open()))
    g = Counter()
    for r in read("closed"):
        panel = int(r["panels"])
        m = r["method"]
        key = (r["family"], r["parity"], m)
        target = min(panel - 1, 9) if m != "uniform" else 0
        assert 1 <= panel <= 29 and len(r["picks"].split()) == target
        assert all(0 <= int(z) < 4950 for z in r["picks"].split())
        if r["witness"] == "1":
            assert r["parity"] == r["verdict"] == "0"
        else:
            assert int(r["verdict"]) == int(int(r["singles"]) >= 9)
            assert panel == 29 or panel - int(r["singles"]) == 21
        for name, value in (
            ("n", 1),
            ("panels", panel),
            ("bits", panel * 51),
            ("errors", int(r["parity"] != r["verdict"])),
            ("witness", int(r["witness"])),
        ):
            g[key, name] += value
    assert len(rows) == 96
    for r in rows:
        key = (r["family"], r["parity"], r["policy"])
        for name in ("n", "panels", "bits", "errors", "witness"):
            assert g[key, name] == int(r[name])
    follow = load("half")
    controls = load("controls")
    h = Counter()
    for r in read("half"):
        kind = r["family"]
        hit1 = int(r["first"])
        hit2 = int(r["second"])
        assert (hit1 >= 2) == (hit2 < 0)
        alive = hit1 < 2 and hit2 < 2
        h[kind, "n"] += 1
        h[kind, "cost"] += 50 + 50 * (hit1 < 2) + 51 * alive
        h[kind, "conditional"] += alive and (hit1 + hit2 == 1)
        for m in follow[kind]["results"]:
            v = int(r[m])
            assert (v >= 0) == alive
            h[kind, m, "all"] += not alive or v
            h[kind, m, "conditional"] += alive and hit1 + hit2 == 1 and v
    for k in FAMILIES[:-1]:
        for metric in ("n", "cost", "conditional"):
            assert h[k, metric] == follow[k][metric]
        for m, stats in follow[k]["results"].items():
            assert h[k, m, "all"] == stats["all"] and h[k, m, "conditional"] == stats["conditional"]
        assert controls["cases"][k]["joint"] == h[k, "pair", "conditional"]
    print("Recounted 196,608 policy runs and 57,344 follow-up trials.", flush=True)


def bounds():
    obj = load("bounds")
    assert Fraction(obj["odd"]) < Fraction(1, 100) < Fraction(obj["odd_ten"])

    # Independent expansion by specimen, discarding multiple hits.
    def tail(blocks):
        p = [1] + [0] * 29
        den = 1
        for n, x, z, d in blocks:
            den *= d**n
            for _ in range(n):
                p = [z * m + x * l for m, l in zip(p, [0] + p)]
        return Fraction(sum(p[9:]), den)

    assert 1 - tail([(20, 51, 49, 100), (9, 1, 1, 2)]) == Fraction(obj["odd"])
    assert 1 - tail([(19, 51, 49, 100), (10, 50001, 49999, 100000)]) == Fraction(obj["odd_ten"])
    values = []
    for a in range(21):
        for b in range(10):
            values.append(tail([(a, 833, 2042, 3300), (b, 49, 121, 194), (29 - a - b, 0, 99, 100)]))
    assert max(values) == Fraction(obj["even"]) < Fraction(1, 100)
    print("Verified risks for nine choices and the tenth-choice counterexample.", flush=True)


def full():
    with tempfile.TemporaryDirectory(prefix="blind-replay-") as folder:
        p = Path(folder)
        (p / "data").mkdir()
        (p / "lean").mkdir()
        for f in [*ROOT.glob("*.py"), ROOT / "evaluate.cpp", ROOT / "lean/Template.txt"]:
            shutil.copy(f, p / f.relative_to(ROOT))
        for name in ("train", "deploy", "report", "half", "controls", "guarantee", "emit"):
            subprocess.run(
                [sys.executable, "-B", name + ".py"], check=True, cwd=p, stdout=subprocess.DEVNULL
            )
        assert (p / "lean/Model.lean").read_bytes() == (ROOT / "lean/Model.lean").read_bytes()
        assert {f.name for f in DATA.iterdir()} == {f.name for f in (p / "data").iterdir()}
        for f in DATA.iterdir():
            read = gzip.decompress if f.suffix == ".gz" else bytes
            assert read(f.read_bytes()) == read((p / "data" / f.name).read_bytes()), f.name
        print("Full retraining and all replayed decisions agree.", flush=True)


def main():
    if not __debug__:
        raise SystemExit("Please turn on assertions.")
    cli = argparse.ArgumentParser()
    cli.add_argument("--full", action="store_true")
    cli.add_argument("--lean", action="store_true")
    opts = cli.parse_args()
    for h in ("design", "frozen", "followup", "evidence"):
        for row in (ROOT / (h + ".sha256")).read_text().splitlines():
            digest, name = row.split()
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    audit_pilot(audit_fit())
    recount()
    bounds()
    if opts.full:
        full()
    if opts.lean:
        subprocess.run(["bash", "lean/check.sh"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
