"""Recover the observed cycles of all wrong complete views from the original renderer."""

import argparse
import csv
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "hidden-directions"
sys.path.insert(0, str(OLD))
from reader import Reader, expand, trained


def rows(name):
    with (OLD / "data" / f"{name}.csv").open() as f:
        return [
            (j, [r[k] for k in ("view", "centre", "radius", "periods")])
            for j, r in enumerate(csv.DictReader(f))
            if 0 <= int(r["cycle_true_edges"]) < 512
        ]


def recover(x):
    """Rebuild the cycle from distance-one neighbours in anonymous state records."""
    words = [int.from_bytes(b.tobytes(), "little") for b in np.packbits(x.T, axis=1)]
    who = {v: i for i, v in enumerate(words)}
    assert len(who) == len(words)
    toggles = [1 << i for i in range(len(x))]
    # Follow edges from one vertex, ruling out forks, repeated vertices or multiple cycles.
    order = [0]
    while len(order) <= len(words):
        v = words[order[-1]]
        neighbours = [who[v ^ t] for t in toggles if v ^ t in who]
        assert len(neighbours) == 2
        if len(order) > 1:
            neighbours.remove(order[-2])
        order.append(min(neighbours))
    assert order.pop() == 0 and sorted(order) == list(range(len(words)))
    return order


def recover_one(read, gate, points, ids):
    raw, st = read(gate, points=points)
    x = expand(raw, 512)
    assert np.bincount(st).tolist() == [256, 128, 64, 32, 16, 8, 4, 2, 1]
    labels = ids[recover(x[st == 0])]
    # The stored cycle starts at label zero, taking its lower-numbered neighbour first.
    labels = np.roll(labels, -int(labels.argmin()))
    if labels[1] > labels[-1]:
        labels = np.r_[labels[0], labels[:0:-1]]
    return " ".join(map(str, labels))


def generate(jobs):
    read = Reader().read
    gate = trained()
    out = []
    for name in ["views", "fresh"]:
        selection = rows(name)
        with tempfile.TemporaryDirectory() as d:
            directory = Path(d)
            flags = ["--fresh"] if name == "fresh" else []
            subprocess.run(
                [sys.executable, "-B", OLD / "prepare.py", directory, "--jobs", str(jobs), *flags],
                check=True,
            )
            with np.load(directory / "answer.npz") as a:
                indices = a["location"].argsort()
                names = a["keys"]
            data = np.load(directory / "views.npy", mmap_mode="r")

            def run(row, data=data, indices=indices, names=names):
                i, key = row
                return [*key, recover_one(read, gate, data[indices[i]], names[i])]

            with ThreadPoolExecutor(jobs) as executor:
                out.extend(executor.map(run, selection))
            del run, data
        print(name, len(selection), "cycles reconstructed", flush=True)
    assert len(out) == 473
    return [["view", "centre", "radius", "periods", "cycle"], *out]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument("--write", action="store_true", help="Replace the saved orders")
    args = p.parse_args()
    if not __debug__ or args.jobs < 1:
        p.error("Enable assertions and specify positive jobs")
    result = generate(args.jobs)
    dest = ROOT / "data" / "orders.csv"
    if args.write:
        dest.parent.mkdir(exist_ok=True)
        with dest.open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(result)
    else:
        with dest.open() as f:
            assert result == list(csv.reader(f))
        print("Every original and fresh order matches the archive.")
