"""Compile the two frozen anonymous scorers to finite tables only on states of length <= 9."""

import itertools
import json
import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from train import DATA, forward

ROOT = Path(__file__).resolve().parent


def parameters(name):
    obj = json.loads((DATA / "model.json").read_text())
    runs = obj["runs"][name]
    fit = runs["fits"][runs["selected"]]
    return [np.asarray(a) for a in fit["weights"]]


def score(name, rows):
    x = np.asarray(rows, dtype=np.float64)
    return np.rint(forward(parameters(name), x)[1] * 1000000).astype(np.int32)


def compact(path):
    def row(xs):
        return tuple(xs.count(i) for i in range(8))

    states = [
        row(xs) for k in range(10) for xs in itertools.combinations_with_replacement(range(8), k)
    ]
    indices = {r: i for i, r in enumerate(states)}
    assert len(indices) == 24310
    transitions = np.zeros((len(states), 8), dtype=np.uint16)
    for i, r in enumerate(states):
        if sum(r) == 9:
            break
        for b in range(8):
            moved = list(r)
            moved[b] += 1
            transitions[i, b] = indices[tuple(moved)]
    joint = score("joint", states)
    features = []
    ids = []
    for length in range(1, 10):
        for total in range(length + 1):
            for (hi, ni), (hj, nj) in itertools.combinations_with_replacement(
                [(h, n) for h in range(length + 1) for n in range(h, length + 1)], 2
            ):
                if hi + hj > total:
                    continue
                features.append([ni, hi, nj, hj, length, total])
                ids.append(10000 * (length * 10 + total) + 100 * (10 * hi + ni) + 10 * hj + nj)
    ind = np.full(1000000, -2147483648, dtype=np.int32)
    ind[ids] = score("individual", features)[:, 1]
    with path.open("wb") as f:
        for a in (transitions, joint, ind):
            a.tofile(f)


def main():
    with tempfile.TemporaryDirectory(prefix="blind-export-") as tmp:
        path = Path(tmp)
        compact(path / "weights")
        subprocess.run(
            [
                os.environ.get("CXX", "g++"),
                "-std=c++17",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-o",
                str(path / "evaluate"),
                str(ROOT / "evaluate.cpp"),
            ],
            check=True,
        )
        subprocess.run([str(path / "evaluate"), str(path / "weights")], cwd=DATA, check=True)
        for name in ["closed.csv", "histories.csv", "common.csv", "paired.csv"]:
            import gzip

            raw = DATA / name
            raw.with_suffix(".csv.gz").write_bytes(gzip.compress(raw.read_bytes(), mtime=0))
            raw.unlink()


if __name__ == "__main__":
    main()
