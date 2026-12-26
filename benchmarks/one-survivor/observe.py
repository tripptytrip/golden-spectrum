"""Select a half using only the unordered observation cloud and its reconstructed cycle."""

import argparse
import csv
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from audit import direct, same, tested
from geometry import examine, orientations, seam
from rebuild import OLD, ROOT, Reader, expand, recover, rows, trained

sys.path.insert(0, str(OLD))
import prepare


def propose(points, order):
    """All predictors are computed before the original identities are consulted."""
    n = len(points)
    m = n // 2
    p = points - points.mean(axis=0)
    gram = p.T @ p
    axis = np.linalg.eigh(gram)[1][:, -1]
    pca = (p @ axis).argsort()[:m]
    curve = p[order]
    cum = np.vstack([np.zeros(2), np.cumsum(curve, axis=0)])
    spread = ((cum[m:-1] - cum[:m]) ** 2).sum(1)
    delta = curve - np.roll(curve, 1, axis=0)
    norm = np.linalg.norm(delta, axis=1)
    scaled = ((delta @ np.linalg.inv(gram)) * delta).sum(1)
    local = norm / (np.roll(norm, 1) + np.roll(norm, -1))

    def half(i):
        return order[(i + np.arange(m)) % n]

    assert np.isfinite(local).all()
    return (
        {
            "principal": pca,
            "mean_separation": half(spread.argmax()),
            "longest": half(norm.argmax()),
            "normalised": half(scaled.argmax()),
            "local": half(local.argmax()),
        },
        int(local.argmax()),
        float(local.max()),
    )


def contiguous(half, n):
    selected = np.zeros(n, dtype=bool)
    selected[half] = True
    return int(np.count_nonzero(selected != np.roll(selected, 1)) == 2)


def score(points, labels, raw, stage, ident):
    n = len(points)
    m = n // 2
    if (stage == 0).sum() != m:
        return "incomplete", None
    assert np.bincount(stage).tolist() == [m >> i for i in range(m.bit_length())]
    first = expand(raw[stage == 0], n)
    order = np.array(recover(first))
    predicted, idx, ratio = propose(points, order)
    c = labels[order].tolist()
    if all((v - c[i - 1]) % n in [1, n - 1] for i, v in enumerate(c)):
        return "correct", None
    assert n == len(set(c))
    k = seam(c)
    valid = []
    if k is not None:
        valid = [a for a in (examine(o) for o in orientations(c, k[0])) if a.applies]
    if valid:
        hits, _ = tested(valid[0])
    else:
        hits = direct(c)
    count = len(same(hits))
    initial = sum(w == v == m for w, b, v, d in hits)
    results = {name: contiguous(labels[half], n) for name, half in predicted.items()}
    if initial == 0:
        assert not any(results.values())
    assert all(
        np.any(
            np.all(first == np.isin(np.arange(n), half), axis=1)
            | np.all(first != np.isin(np.arange(n), half), axis=1)
        )
        for half in predicted.values()
    )
    rec = {
        **dict(zip(["view", "centre", "radius", "periods"], ident, strict=True)),
        "size": n,
        "applies": int(bool(valid)),
        "same_depth": count,
        "first": initial,
        "all_shared": len(hits),
        "unused_identified": int(k is not None and idx == k[0]),
        **results,
        "local_ratio": format(ratio, ".9g"),
    }
    return "wrong", rec


def make_new(directory, jobs):
    rng = np.random.default_rng(26001227)
    grid = np.column_stack(
        [rng.uniform(a, b, 128) for a, b in [(0, 0.35), (0, 2 * np.pi), (-0.25, 0.25), (0.45, 1.6)]]
    )
    y = prepare.simulate.sitnikov(4096, 256, jobs, grid=grid)[3].reshape(-1, 256, 2)
    prepare.anonymise(directory, y, rng, [len(y)], grid=grid)
    return [
        (i, ["new", str(i // 12), str(prepare.simulate.R[i % 12 // 4]), str(2 ** (i % 4))])
        for i in range(len(y))
    ]


def main(jobs, write):
    gate = trained()
    read = Reader().read
    all_rows = []
    summary = {}
    for name in ("views", "fresh", "new"):
        with tempfile.TemporaryDirectory() as work:
            directory = Path(work)
            if name == "new":
                selection = make_new(directory, jobs)
            else:
                flags = ["--fresh"] if name == "fresh" else []
                subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        OLD / "prepare.py",
                        directory,
                        "--jobs",
                        str(jobs),
                        *flags,
                    ],
                    check=True,
                )
                selection = rows(name)
            with np.load(directory / "answer.npz") as answers:
                index = answers["location"].argsort()
                names = answers["keys"]
            data = np.load(directory / "views.npy", mmap_mode="r")

            def attempt(item, data=data, index=index, names=names):
                j, ident = item
                points = data[index[j]]
                raw, stage = read(gate, points=points)
                return score(points, names[j], raw, stage, ident)

            with ThreadPoolExecutor(jobs) as executor:
                outputs = list(executor.map(attempt, selection))
            del attempt, data
        records = [r for k, r in outputs if k == "wrong"]
        if name != "new":
            assert len(records) == len(selection)
        counts = {
            k: sum(status == k for status, r in outputs) for k in ["correct", "incomplete", "wrong"]
        }
        keys = [
            "applies",
            "unused_identified",
            "principal",
            "mean_separation",
            "longest",
            "normalised",
            "local",
        ]
        summary[name] = {
            "tested": len(selection),
            **counts,
            **{k: sum(r[k] for r in records) for k in keys},
            "unique_first": sum(r["first"] == 1 for r in records),
            "unique_same_depth": sum(r["same_depth"] == 1 for r in records),
            "local_and_unique_first": sum(r["first"] == 1 and r["local"] == 1 for r in records),
        }
        print(name, summary[name], flush=True)
        all_rows.extend(records)
    file = ROOT / "data/observations.csv"
    report = ROOT / "data/observations.json"
    if write:
        with file.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()), lineterminator="\n")
            writer.writeheader()
            writer.writerows(all_rows)
        report.write_text(json.dumps(summary, indent=2) + "\n")
    else:
        with file.open() as f:
            for saved, now in zip(csv.DictReader(f), all_rows, strict=True):
                for k, v in now.items():
                    if k == "local_ratio":
                        assert np.isclose(float(saved[k]), float(v), rtol=1.0e-6)
                    else:
                        assert saved[k] == str(v), (k, saved[k], v)
        assert json.loads(report.read_text()) == summary
        print("Measurement checks replayed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if not __debug__ or args.jobs < 1:
        parser.error("Enable assertions and specify positive jobs")
    main(args.jobs, args.write)
