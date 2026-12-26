"""Standard library checks. Add --full to retrain and resimulate. Use --lean for proofs."""

import argparse
import csv
import gzip
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from itertools import pairwise, product
from pathlib import Path

from audit import DATA, ROOT, check
from emit import lean_source


def recount_transitions():
    obj = json.loads((DATA / "model.json").read_text())
    stats = json.loads((DATA / "audit.json").read_text())["transitions"]
    with (DATA / "transitions.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 288
    for level, group in obj["runs"].items():
        assert group["selected"] == min(range(3), key=lambda j: group["fits"][j]["validation"])
        for i, fit in enumerate(group["fits"]):
            assert [fit["step"], fit["validation"]] == min(fit["curve"], key=lambda x: x[1])
            mat, b, w, c = fit["weights"]
            sub = [r for r in rows if r["training_depth"] == level and int(r["fit"]) == i]
            assert len(sub) == 48
            count = 0
            margin = []
            for r in sub:
                x = int(r["input"])
                e = int(r["record"])
                features = [x, *[1 if v == "1" else -1 for v in format(e, "04b")[::-1]]]
                h = [b[j] + sum(mat[k][j] * features[k] for k in range(5)) for j in range(24)]
                z = c[0] * 1000 + sum(weight * max(0, v) for weight, v in zip(w, h, strict=True))
                assert z == int(r["numerator"])
                y = int(z >= 500000) - int(z <= -500000)
                t = x if e == 15 else (-x if e == 0 else 0)
                assert (y, t) == (int(r["output"]), int(r["expected"]))
                margin.append(abs(abs(z) - 500000))
                count += int(y == t)
            assert stats[f"{level}-{i}"] == {
                "selected": i == group["selected"],
                "correct": count,
                "margin": min(margin),
            }
    html = (ROOT / "explore.html").read_text()
    embedded = json.loads(
        html.split('id="parameters" type="application/json">')[1].split("</script>")[0]
    )
    assert embedded == {
        level: group["fits"][group["selected"]]["weights"] for level, group in obj["runs"].items()
    }
    assert (ROOT / "lean/Weights.lean").read_text() == lean_source()


def check_suite():
    with (DATA / "certificate.csv").open() as f:
        tests = list(csv.DictReader(f))
    words = [tuple(map(int, r["word"].split())) for r in tests]
    assert len(words) == len(set(words)) == 44
    for w, r in zip(words, tests, strict=True):
        v = math.prod(1 if x == 15 else -1 if x == 0 else 0 for x in w)
        assert v == int(r["learned"]) == int(r["expected"])
    # Exhaust all 27² choices of the first two columns. For each mixed symbol
    # ask independently which of its 27 possible columns pass its own tests.
    columns = list(product((-1, 0, 1), repeat=3))

    def passes(test, a, b, c):
        s = 1
        for symbol in words[test]:
            s = (a if symbol == 15 else b if symbol == 0 else c)[s + 1]
        return s == int(tests[test]["expected"])

    possibilities = 0
    for a, b in product(columns, repeat=2):
        if not all(passes(k, a, b, None) for k in (0, 1)):
            continue
        count = 1
        for i in range(14):
            assert all(set(words[k]) - {0, 15} == {i + 1} for k in range(2 + 3 * i, 5 + 3 * i))
            count *= sum(
                all(passes(k, a, b, c) for k in range(2 + 3 * i, 5 + 3 * i)) for c in columns
            )
            if not count:
                break
        possibilities += count
    assert possibilities == 1


def check_routes():
    obj = json.loads((DATA / "routes.json").read_text())
    audit = json.loads((DATA / "audit.json").read_text())["routes"]
    with (DATA / "routes.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 4 * (17 + 61 + 8 + 16 * 6)
    for key in obj:
        for m, v in obj[key].items():
            sub = [r for r in rows if r["task"] == key and r["method"] == m]
            assert len(sub) == v["n"]
            assert sum(r["direct"] == r["truth"] for r in sub) == v["direct"]
            assert sum(r["hit"] == r["truth"] for r in sub) == v["hit"]
            exact = 0
            for r in sub:
                a = list(map(int, r["route"].split()))
                assert a[0] == int(r["t"])
                assert all(x > int(r["hi"]) for x in a[:-1])
                assert a[-1] == int(r["hit"]) or (r["hit"] == "0" and a[-1] < int(r["lo"]))
                assert sum(x - 1 for x in a[:-1]) == int(r["cost"])
                exact += int(all(u == 2 * v for u, v in pairwise(a)) and a[-1] == int(r["truth"]))
            assert audit[key][m]["exact_routes"] == exact
            assert audit[key][m]["right_final_only"] == v["hit"] - exact


def recount_graphs():
    obj = json.loads((DATA / "graphs.json").read_text())
    with gzip.open(DATA / "graphs.csv.gz", "rt") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1280 and len({(r["id"], r["depth"]) for r in rows}) == 1280
    for field in ("spurious", "unrelated"):
        assert sum(int(r[field]) for r in rows) == obj[field]
    empty = "0" * 12
    for key, methods in obj["results"].items():
        sub = [r for r in rows if r["depth"] == key]
        assert len(sub) == 256
        for m, v in methods.items():
            assert v["connected"] == sum(r[m] == r["truth"] != empty for r in sub)
            assert v["broken"] == sum(r[m] == r["truth"] == empty for r in sub)
            assert v["silent_connected"] == sum(r[m] == empty != r["truth"] for r in sub)
    for row in rows:
        assert row["trained"] == row["symbolic"] == row["truth"]


def recount_risk():
    obj = json.loads((DATA / "reliability.json").read_text())
    for arm, worlds in obj.items():
        k, r = map(int, arm.split("-"))
        for name, stats in worlds.items():
            assert stats["n"] == 1024
            assert 0 <= stats["whole"] <= stats["correct"] <= stats["n"]
            assert stats["budget"] == 9216 * max(r, 1) * k
            assert stats["cost"] <= stats["budget"] * stats["n"]
            e = (
                0
                if not r
                else sum(
                    math.comb(r, j) * 0.01**j * 0.99 ** (r - j) for j in range(r // 2 + 1, r + 1)
                )
            )
            m = 8448 + int(name == "broken")
            prob = (1 - 2 ** (1 - k)) ** m * (1 - e) ** ((9216 - m) * k)
            assert abs(prob - stats["full_probability"]) < 1e-10


def two_worlds():
    # Same adjacent pair distributions, opposite endpoints. Enumerate the complete population.
    for d in (2, 10, 100):
        counts = []
        for world in range(2):
            pop = []
            for s, i in product((-1, 1), range(d)):
                path = [s]
                for j in range(d):
                    changed = i == j if world else i == 0
                    path.append(-path[-1] if changed else path[-1])
                assert path[-1] == s * (-1 if world else 1)
                pop.append(path)
            counts.append([Counter((p[j], p[j + 1]) for p in pop) for j in range(d)])
        assert counts[0] == counts[1]


def full():
    env = dict(
        os.environ,
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
        PYTHONDONTWRITEBYTECODE="1",
    )
    with tempfile.TemporaryDirectory(prefix="replay-compose-") as folder:
        study = Path(folder) / "compose-measurements"
        shutil.copytree(
            ROOT, study, ignore=shutil.ignore_patterns("data", "*.olean", ".venv", "__pycache__")
        )
        (study / "data").mkdir()
        old = ROOT.parent / "learned-measurement"
        if not old.is_dir():
            raise SystemExit("Full replay also needs the sibling learned-measurement directory.")
        shutil.copytree(
            old, study.parent / old.name, ignore=shutil.ignore_patterns(".venv", "__pycache__")
        )
        for module in ("reuse", "train", "audit", "graphs", "reliability", "emit"):
            subprocess.run([sys.executable, "-B", module + ".py"], cwd=study, env=env, check=True)
        for file in DATA.iterdir():
            if not file.is_file():
                continue
            unpack = gzip.decompress if file.suffix == ".gz" else bytes
            assert unpack(file.read_bytes()) == unpack((study / "data" / file.name).read_bytes()), (
                file.name
            )
        assert (study / "lean/Weights.lean").read_bytes() == (
            ROOT / "lean/Weights.lean"
        ).read_bytes()
    print(
        "Full replay matched the model, routes, graphs, reliability experiment and exported parameters."
    )


def main():
    if not __debug__:
        raise SystemExit("Please enable Python assertions.")
    p = argparse.ArgumentParser()
    p.add_argument("--full", action="store_true")
    p.add_argument("--lean", action="store_true")
    a = p.parse_args()
    for name in ("design.sha256", "frozen.sha256", "evidence.sha256"):
        check(name)
    recount_transitions()
    check_suite()
    check_routes()
    recount_graphs()
    recount_risk()
    two_worlds()
    print(
        "Verified 288 transitions, uniqueness from 44 words, 728 routes, 1,280 graphs and the counterexample.",
        flush=True,
    )
    if a.full:
        full()
    if a.lean:
        subprocess.run(["bash", "lean/check.sh"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
