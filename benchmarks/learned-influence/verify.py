"""Verify the saved study and optionally train the entire experiment again."""

import os

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

import argparse
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import audit
import bounds
import certificate
import discrete
import figure
import repeat
import routes
import score
import tables
import train
from game import ROOT


def compare(name, value):
    def check(a, b, path):
        if isinstance(a, dict):
            assert a.keys() == b.keys(), path
            for key, v in a.items():
                check(v, b[key], path + "/" + key)
        elif isinstance(a, list):
            assert len(a) == len(b), path
            for k, x in enumerate(a):
                check(x, b[k], path + "/" + str(k))
        elif isinstance(a, float):
            assert abs(a - b) < 1e-10, (path, a, b)
        else:
            assert a == b, (path, a, b)

    check(score.read(name), value, name)
    print("Verified", name, flush=True)
    return value


def check_data(jobs, full):
    if full:
        fits = compare("fits", train.suite(jobs))
        extra = compare("repeat", repeat.replicate(jobs))
        hard = compare("discrete", discrete.suite(jobs))
        new = compare("predictors", tables.refit(jobs))
        for name, group in [("fits", fits), ("repeat", extra), ("discrete", hard)]:
            for old, r in zip(score.read(name), group, strict=True):
                assert old["params"] == r["params"]
        for i, row in new.items():
            assert score.read("predictors")[i]["w"] == row["w"]
        print("The 58 score fits and 12 selected outcome predictors match exactly.")
    else:
        fits, extra, hard, new = (
            score.read(n) for n in ["fits", "repeat", "discrete", "predictors"]
        )
    compare("scores", score.study(fits))
    compare("routes", routes.suite(fits, new, jobs))
    compare("certificate", certificate.suite(fits, extra))
    check = compare("bounds", bounds.suite(hard, new, jobs))
    for mode, e in check["envelopes"].items():
        assert e["mean"]["max_all"] < (0.01224 if mode == "one" else 0.02623)
        assert e["mean"]["max_four"] < (0.00722 if mode == "one" else 0.00657)
    assert all(row["identical"] for row in check["routes"])
    assert all(
        r["all"]["success"] == 16384 for row in check["routes"] for r in row["predicted"].values()
    )
    print(audit.suite(fits, hard, new), flush=True)


def bundle(args):
    for line in (ROOT / "evidence.sha256").read_text().splitlines():
        key, path = line.split("  ", 1)
        assert sha256((ROOT / path).read_bytes()).hexdigest() == key, path
    subprocess.run([os.sys.executable, "-B", str(ROOT / "viewer.py"), "--check"], check=True)
    assert figure.build() == (ROOT / "chart.tex").read_text()
    if args.lean:
        subprocess.run(["bash", str(ROOT / "lean/check.sh")], check=True)
    if args.paper:
        with TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "influence.pdf"
            subprocess.run(["bash", str(ROOT / "render.sh"), str(pdf)], check=True)
            assert pdf.read_bytes() == (ROOT / "influence.pdf").read_bytes()
    print("Verified bundle.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use ordinary Python with assertions enabled.")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--jobs", type=int, default=4)
    cli.add_argument("--full", action="store_true")
    cli.add_argument("--lean", action="store_true")
    cli.add_argument("--paper", action="store_true")
    args = cli.parse_args()
    bundle(args)
    check_data(args.jobs, args.full)
