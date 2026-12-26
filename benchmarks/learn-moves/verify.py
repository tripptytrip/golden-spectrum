"""Check the frozen results. No network requests are made by the benchmark."""

import argparse
import gzip
import json
import subprocess
import tempfile
from hashlib import sha256
from pathlib import Path

import numpy as np

import exact
import partial
import report
import stress
import viewer
from experiment import DATA, ROOT, SERIES, best, build, evaluate, net, sample
from gate import certified
from model import fit, gains


def integrity():
    for p in ROOT.glob("*.sha256"):
        for line in p.read_text().splitlines():
            sig, name = line.split("  ", 1)
            assert sha256((ROOT / name).read_bytes()).hexdigest() == sig, name


def compare(exe, root):
    ref = root / "reference"
    subprocess.run(
        [
            "g++",
            "-O2",
            "-std=c++17",
            "-Wall",
            "-Werror",
            str(ROOT / "reference.cpp"),
            "-o",
            str(ref),
        ],
        check=True,
    )
    for n in (4, 8, 32, 33, 63, 64, 100, 128):
        for q in (1, 2, 3):
            w = np.random.default_rng([261226990, n, q]).permutation(2 * n)
            params = (w, q, 261226991, [1, 37, 3072])
            fast = sample(exe, *params)
            slow = sample(ref, *params)
            assert all(np.array_equal(x, y) for x, y in zip(fast, slow, strict=True))
    print("Fast sampler matches the independent bit-by-bit counter for 24 streams.")


def check_final():
    count = 0
    for series, (n, q, number) in SERIES.items():
        rows = json.loads((DATA / (series + ".json")).read_text())["rows"]
        with gzip.open(DATA / (series + ".txt.gz"), "rt") as src:
            records = [np.fromstring(line, dtype=np.int64, sep=" ") for line in src]
        assert len(rows) == len(records) == number
        for row, v in zip(rows, records, strict=True):
            w = np.array(row["wiring"])
            z = np.array([1 if x == "1" else -1 for x in row["start"]])
            assert sorted(w.tolist()) == list(range(2 * n))
            got = evaluate(series, row["seed"], w, z, v, True)
            assert got == row["fits"][-1], (series, row["seed"])
            models, edges, signs, _ = fit(v)
            optimal = got["scores"]["pooled"]["regret"] == 0
            if q != 2:
                assert certified(v, edges, signs, w, q) and optimal
            # Directly score the chosen flips and compare each with the entire menu.
            a, h = models["pooled"]

            def score(x):
                return a @ x - x @ h @ x / 2

            prior = net(n, q, row["initial"])
            for ids, pred, s, actual in got["scores"]["pooled"]["moves"]:
                one, two = gains(a, h, z)
                peak = max(one.max(), two[np.triu_indices(len(z), 1)].max())
                before = score(z)
                z[ids] *= -1
                assert abs(peak - pred * v[0]) < 1e-5 and abs(score(z) - before - peak) < 1e-5
                first, second = set(w[:n]), set(w[n:])
                on = set(np.flatnonzero(z > 0))
                repeated = sum(i in on and j in on for i, j in zip(w[:n], w[n:], strict=True))
                check = [len(first & on), len(second & on), repeated, n + repeated - len(on)]
                assert check == s and net(n, q, check) - prior == actual
                prior += actual
            assert best(n, q) - prior == got["scores"]["pooled"]["regret"]
            count += 1
    print(
        "Refitted all",
        count,
        "archived final models, rescored every selected edit and checked stopping outcomes.",
    )


def summary():
    obj = report.summarize()
    assert obj == json.loads((DATA / "summary.json").read_text())
    assert sum(r["total"] for r in obj["guard"].values()) == 490
    assert sum(r["total"] for r in obj["partial"].values()) == 240
    p = obj["main"]["old"]["snapshots"][-1]["methods"]
    assert [p[k]["optimal"] for k in ("pooled", "raw", "sparse", "singles")] == [20, 7, 3, 3]
    assert p["pooled"]["better"] == p["pooled"]["partners"] == p["pooled"]["pairs"] == 31
    print("Recounted all primary, veto and fallback summaries.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lean", action="store_true")
    parser.add_argument("--full", action="store_true")
    opt = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Assertions required")
    integrity()
    assert viewer.source() == (ROOT / "explore.html").read_text()
    exact.main()
    check_final()
    summary()
    if opt.lean:
        subprocess.run(["bash", str(ROOT / "lean/check.sh")], check=True)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        exe = root / "sample"
        build(exe)
        compare(exe, root)
        if opt.full:
            stress.run(exe, root)
            partial.run(exe, root)
            for name in ("guard.csv", "partial.csv"):
                assert (root / name).read_bytes() == (DATA / name).read_bytes()
            print("Reproduced every training stream, all checkpoints and both follow-up ledgers.")
    print("Checks passed.")


if __name__ == "__main__":
    main()
