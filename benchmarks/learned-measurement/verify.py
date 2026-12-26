"""Independent standard-library recount, with an optional full replay."""

import argparse
import csv
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def audit():
    for doc in ("frozen.sha256", "data/choices.sha256", "evidence.sha256"):
        for line in (ROOT / doc).read_text().splitlines():
            digest, path = line.split()
            assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
    report = json.loads((DATA / "summary.json").read_text())
    fit = json.loads((DATA / "model.json").read_text())
    for entry in fit.values():
        assert entry["selected"] == min(range(3), key=lambda i: entry["fits"][i]["loss"])
    with (DATA / "choices.csv").open() as f:
        choices = list(csv.DictReader(f))
    assert len(choices) == 92
    for name, r in report["sizes"].items():
        menu, base = name.split("-")
        rows = [c for c in choices if c["menu"] == menu]
        assert len(rows) == r["n"] == len({a["t"] for a in rows})
        for field in ("size", "line", "nearest", "s0", "s1", "s2"):
            scale = int(base) ** (2 if menu == "gap" else 1)
            assert sum(int(a[field]) * scale == int(a["t"]) for a in rows) == r[field]
        assert all(a["size"] == a["s2"] for a in rows)
    counts = defaultdict(dict)
    seen = set()
    cases = {}
    by_id = {}
    with gzip.open(DATA / "trials.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            n, t, b, k, i = map(int, [r[a] for a in ("repeats", "target", "base", "history", "id")])
            m, x, s = r["method"], int(r["choice"]), int(r["orientation"])
            y, v = float(r["latent"]), float(r["observed"])
            block = f"{'original' if t == 176 else 'switch'}-{n}-{k}"
            assert (65 <= x <= 127 if t == 176 else 50 <= x <= 103) and abs(s) == 1
            assert 0 <= i < 128
            assert (n, t, b, k, i, m) not in seen
            seen.add((n, t, b, k, i, m))
            assert cases.setdefault((n, t, b, i), y) == y
            assert by_id.setdefault((n, t, b, i, x), v) == v
            stats = counts[block].setdefault(m, dict(total=0, exact=0, direction=0))
            stats["total"] += 1
            stats["exact"] += int(x * b == t)
            stats["direction"] += int(s * v * y > 0)
    assert len(cases) == 3328 and len(seen) == 3328 * 27
    assert counts == report["panels"]
    print("Checked the model selection, 92 menus and 89,856 method records for 3,328 distinct cases.")


def replay():
    env = dict(
        os.environ,
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        PYTHONDONTWRITEBYTECODE="1",
    )
    with tempfile.TemporaryDirectory(prefix="measure-replay-") as d:
        temp = Path(d)
        (temp / "data").mkdir()
        for pattern in ("*.py", "*.md", "*.sha256"):
            for p in ROOT.glob(pattern):
                shutil.copy2(p, temp / p.name)
        for program in ("train.py", "choose.py", "score.py"):
            subprocess.run([sys.executable, "-B", program], cwd=temp, env=env, check=True)
        for name in ("model.json", "choices.csv", "choices.sha256", "summary.json", "trials.csv.gz"):

            def payload(path):
                blob = path.read_bytes()
                return gzip.decompress(blob) if name.endswith(".gz") else blob

            assert payload(DATA / name) == payload(temp / "data" / name), name
        print("Full replay matched the weights, selections, decision records and summary.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable Python assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    audit()
    if args.full:
        replay()
