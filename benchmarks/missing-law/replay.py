"""Regenerate all results in an empty folder and compare with the archived evidence."""

import argparse
import gzip
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    if not __debug__:
        raise SystemExit("Run Python without -O")
    p = argparse.ArgumentParser()
    p.add_argument("--jobs", type=int, default=8)
    args = p.parse_args()
    env = dict(
        os.environ,
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        PYTHONDONTWRITEBYTECODE="1",
    )
    with tempfile.TemporaryDirectory(prefix="check-missing-") as folder:
        tmp = Path(folder)
        (tmp / "data").mkdir()
        for pattern in ("*.py", "*.md", "*.sha256"):
            for src in ROOT.glob(pattern):
                shutil.copy2(src, tmp / src.name)

        def run(*cmd):
            subprocess.run([sys.executable, "-B", *cmd], cwd=tmp, env=env, check=True)

        def compare(*files):
            for name in files:
                path = ROOT / "data" / name
                expected = (
                    path.read_bytes()
                    if path.is_file()
                    else gzip.decompress(Path(str(path) + ".gz").read_bytes())
                )
                if (tmp / "data" / name).read_bytes() != expected:
                    raise ValueError(
                        f"Difference in {name}. Check Python, numerical libraries and threads."
                    )
            print("Matched", *files, flush=True)

        run("train.py")
        compare("model.json", "fit.json")
        run("predict.py")
        compare("forecasts.sha256")
        run("reference.py", "--jobs", str(args.jobs))
        run("score.py")
        compare("summary.json", "decisions.csv")
        for script, files in [
            ("audit", ["identities.json"]),
            ("followup", ["additional.json", "additional.csv"]),
            ("relation", ["target.json", "target.csv"]),
            ("gate", ["gate.json", "gate.csv"]),
        ]:
            run(script + ".py")
            compare(*files)
        print("Matched all evidence.")


if __name__ == "__main__":
    main()
