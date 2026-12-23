"""Reproduce all training, scoring and the prospective follow-up in a temporary folder."""

import gzip
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def go():
    if not __debug__:
        raise SystemExit("Enable Python assertions")
    env = dict(
        os.environ,
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        PYTHONDONTWRITEBYTECODE="1",
    )
    with tempfile.TemporaryDirectory(prefix="run-choice-") as folder:
        tmp = Path(folder)
        (tmp / "data").mkdir()
        for pattern in ("*.md", "*.sha256", "*.py"):
            for src in ROOT.glob(pattern):
                shutil.copy2(src, tmp / src.name)

        def run(*args):
            subprocess.run([sys.executable, "-B", *args], env=env, cwd=tmp, check=True)

        run("episodes.py", "train", "valid", "--jobs", "8")
        run("train.py")
        for fname in ("weights.json", "training.json"):
            if (ROOT / "data" / fname).read_bytes() != (tmp / "data" / fname).read_bytes():
                raise ValueError(
                    "Training replay differs in "
                    + fname
                    + ". Check the math libraries and threads."
                )
        print("Training and validation matched.", flush=True)
        run("episodes.py", "test", "missing", "native", "--jobs", "8")
        run("transfer.py")
        run("audit.py", "test", "native", "--jobs", "8")
        run("score.py")
        run("followup.py")
        for name in ("summary.json", "followup-summary.json"):
            a = json.loads((ROOT / "data" / name).read_text())
            b = json.loads((tmp / "data" / name).read_text())
            if a != b:
                raise ValueError(name + " differs")
        for name in ("test-decisions.csv", "native-decisions.csv", "followup.jsonl"):
            ref = ROOT / "data" / name
            archived = ref.read_bytes() if ref.is_file() else gzip.open(str(ref) + ".gz").read()
            if archived != (tmp / "data" / name).read_bytes():
                raise ValueError(name + " differs")
        print("Exact match on all decisions, both summaries and the follow-up.")


if __name__ == "__main__":
    go()
