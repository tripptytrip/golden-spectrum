"""Reproduce synthetic choices, exact finite checks and the optional training replay."""

import os

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"

import argparse
import hashlib
import json
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor
from math import isclose
from pathlib import Path

import audit
import certificates
import evaluate
import follow
import gradient_check
import thresholds
import viewer
from train import ROOT, SEEDS, fit


def compare(actual, expected, loc=""):
    if isinstance(actual, dict):
        assert actual.keys() == expected.keys(), loc
        for k, v in actual.items():
            compare(v, expected[k], loc + "/" + k)
    elif isinstance(actual, list):
        assert len(actual) == len(expected), loc
        for i, (a, b) in enumerate(zip(actual, expected, strict=True)):
            compare(a, b, loc + "/" + str(i))
    elif isinstance(expected, float):
        assert isclose(actual, expected, abs_tol=1e-10, rel_tol=1e-11), (loc, actual, expected)
    else:
        assert actual == expected, (loc, actual, expected)


def saved(name):
    return json.loads((ROOT / "data" / (name + ".json")).read_text())


def basic():
    records = (ROOT / "evidence.sha256").read_text().splitlines()
    for record in records:
        want, name = record.split("  ", 1)
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == want, name
    print(len(records), "files verified")
    assert viewer.build() == (ROOT / "explore.html").read_text()
    gradient_check.check()
    words = audit.check()
    assert words == saved("audit") and sum(w["words"] for w in words) == 3668240
    assert certificates.generate() == (ROOT / "lean" / "Weights.lean").read_text()
    cuts = thresholds.check()
    compare(cuts, saved("thresholds"))
    rows = saved("scores")
    assert len(rows) == 44 and sum(r["layouts"] for r in rows if r["depth"]) == 3840
    for r in rows:
        if r["depth"] == 0:
            compare(evaluate.test(evaluate.weights(ROOT / "data"), r["n"], r["family"], 0), r)
            for c in cuts:
                hi = r["family"] == "route" or r["n"] <= c["last_equal_n"]
                v = r["policies"]["fit" + str(c["seed"])]
                compare(v["root"], 1.0 if hi else 1 / r["n"])
                compare(v["accuracy"], r["bounds"]["adaptive" if hi else "fixed"])
        if r["family"] == "route" and r["depth"] == 8:
            for seed in SEEDS:
                assert r["policies"][f"fit{seed}"]["root"] == 1
    assert len(saved("follow")) == 6
    compare(evaluate.test(evaluate.weights(ROOT / "data"), 3, "route", 8), rows[2])
    print(
        "3,668,240 complete outcomes, policy cutoffs, 14 population tests and one sampled replay passed."
    )


def refit(seed):
    result = fit(seed)
    compare(result, saved(f"fit-{seed}"))
    return result


def full(out):
    with ProcessPoolExecutor(max_workers=min(5, os.cpu_count() or 1)) as pool:
        for record in pool.map(refit, SEEDS):
            (out / f"fit-{record['seed']}.json").write_text(json.dumps(record, indent=2) + "\n")
            print("Fit", record["seed"], "replayed", flush=True)
    compare(list(evaluate.suite(out)), saved("scores"))
    compare(list(follow.suite(out)), saved("follow"))
    print("Five fits, 44 main conditions and six follow-up conditions passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--lean", action="store_true")
    parser.add_argument("--paper", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Please enable Python assertions.")
    basic()
    if args.lean:
        subprocess.run(["bash", str(ROOT / "lean" / "check.sh")], check=True)
    with tempfile.TemporaryDirectory() as folder:
        if args.full:
            full(Path(folder))
        if args.paper:
            pdf = Path(folder) / "rebuilt.pdf"
            subprocess.run(["bash", str(ROOT / "render.sh"), str(pdf)], check=True)
            if pdf.read_bytes() != (ROOT / "delayed.pdf").read_bytes():
                raise ValueError("PDF byte mismatch. Check the reference TeX version.")
            print("PDF bytes match.")


if __name__ == "__main__":
    main()
