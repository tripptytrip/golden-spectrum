"""Rebuild the experiment, with a separate reader process and a locked scoring step."""

import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

# Avoid spawning a BLAS thread for every small conditional-mean calculation.
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

import controls
from diagram import render
from evaluate import (
    agreement,
    all_anchors,
    catalogue,
    certificate,
    expected,
    keys,
    paired,
    structure,
)
from forecast import forecasts, summarize
from reader import Reader, expand, trained
from train import ROOT, run, truth

DATA = ROOT / "data"
RADII = [0.00001, 0.002, 0.02]
T = [1, 2, 4, 8]
PREDICT = ["random", "first", "full", "deeper", "beyond_two", "base_mse", "two", "mean_top_layer"]


def native(x):
    return x.tolist()


def tidy(x):
    if isinstance(x, dict):
        return {k: tidy(v) for k, v in x.items()}
    if isinstance(x, list):
        return [tidy(v) for v in x]
    if isinstance(x, float):
        return float(f"{x:.11g}")
    return x


def compare(actual, old, label):
    if isinstance(actual, dict):
        assert actual.keys() == old.keys(), label
        for k in actual:
            compare(actual[k], old[k], label + "." + k)
    elif isinstance(actual, list):
        assert len(old) == len(actual), label
        for i, (a, b) in enumerate(zip(actual, old, strict=True)):
            compare(a, b, f"{label}[{i}]")
    elif isinstance(actual, float):
        assert np.isclose(actual, old, atol=1.0e-9, rtol=1.0e-8), (label, actual, old)
    else:
        assert actual == old, (label, actual, old)


def save(name, result, write):
    output = DATA / name
    raw = json.loads(json.dumps(result, default=native, allow_nan=False))
    if write:
        output.write_text(json.dumps(tidy(raw), indent=2) + "\n")
    else:
        compare(raw, json.loads(output.read_text()), name)


def csv_file(name, header, rows, write):
    path = DATA / name
    if write:
        with path.open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(
                [format(x, ".12g") if isinstance(x, float) else x for x in row] for row in rows
            )
    else:
        with path.open() as file:
            old = csv.reader(file)
            assert next(old) == header
            for j, (a, b) in enumerate(zip(rows, old, strict=True)):
                for x, y in zip(a, b, strict=True):
                    if isinstance(x, float):
                        assert abs(x - float(y)) < 1e-9 + abs(x) * 1e-8, (name, j, x, y)
                    else:
                        assert str(x) == y, (name, j, x, y)


def retrain(write):
    for revised, name in [(False, "networks"), (True, "revised")]:
        fresh = run(revised)
        dest = DATA / (name + ".json")
        if write:
            dest.write_text(json.dumps(fresh, indent=2) + "\n")
        else:
            old = json.loads(dest.read_text())
            compare(fresh, old, name)
            assert list(map(truth, fresh)) == list(map(truth, old))


def generate(directory, jobs, *mode):
    options = ["--jobs", str(jobs)]

    def execute(file, *args):
        subprocess.run([sys.executable, "-B", ROOT / file, *args], check=True)

    execute("prepare.py", directory, *options, *mode)
    # Neither answer.npz nor an expected catalogue is passed to the reader.
    execute("reader.py", directory / "views.npy", directory / "guesses.npz", *options)


def coarse_test(directory, groups, p):
    names, alternate, q, other = catalogue(directory)
    summary = {}
    for name, primary, second in zip(names, groups, alternate, strict=True):
        summary[name] = {
            "same_scores": np.all(primary == second, axis=1).sum(),
            "exact": second[:, 0].sum(),
            "same_verdict": (primary[:, 0] == second[:, 0]).sum(),
        }
    a, b = p["offset"], q["offset"]
    main, alt = p["cuts"], q["cuts"]
    stage, s2 = p["stage"], q["stage"]
    same = np.array(
        [
            np.array_equal(main[u:v], alt[w:z]) and np.array_equal(stage[u:v], s2[w:z])
            for u, v, w, z in zip(a[:-1], a[1:], b[:-1], b[1:], strict=True)
        ]
    )
    seq = same[other["location"].argsort()]
    for name, group in zip(names, np.split(seq, np.cumsum(other["counts"])[:-1]), strict=True):
        summary[name]["same_entire_output"] = group.sum()
    q.close()
    other.close()
    return summary


def table_rows(names, groups):
    for name, group in zip(names, groups, strict=True):
        times = {
            "early": [0.125],
            "unpaired": [0.125],
            "sitnikov": T,
            "fresh": T,
            "figure": [0.25, 0.5, 1],
        }[name]
        for i, r in enumerate(group):
            trial, h = divmod(i, len(times))
            yield [name, trial // 3, RADII[trial % 3], times[h], *r]


def false_example(pairs, lookup):
    # Use truth order only here to expose the mistakes in the two agreeing views.
    truth = [keys(z) for z in expected(512)]
    out = []
    for h, row in enumerate(pairs):
        for i in row["false_ids"]:
            x, st = lookup(576 + 4 * i + h)
            cycle = certificate(x, st, truth)
            bad = [
                (a, b)
                for a, b in zip(cycle, np.roll(cycle, -1))
                if int(a - b) % 512 not in (1, 511)
            ]
            y, sy = lookup(576 + 4 * i + h + 1)
            assert all(keys(x[st == k]) == keys(y[sy == k]) for k in range(len(truth)))
            assert np.count_nonzero(x[st == 0, 0] != x[st == 0, 256]) == 5
            assert np.count_nonzero(y[sy == 0, 0] != y[sy == 0, 256]) == 5
            out.append(
                {
                    "centre": i // 3,
                    "radius": RADII[i % 3],
                    "times": T[h : h + 2],
                    "wrong_edge_count": len(bad),
                    "inferred_cycle": cycle,
                    "common_correct_questions": [
                        len(keys(x[st == k]) & truth[k]) for k in range(9)
                    ],
                }
            )
    return out


def analyse(main, coarse, fresh, write):
    names, groups, p, a = catalogue(main)
    views = {name: structure(z) for name, z in zip(names, groups, strict=True)}
    print("Recovery", views, flush=True)
    for k, t in [("sitnikov", 4), ("figure", 3)]:
        views[k]["by_radius_and_time"] = groups[names.index(k)][:, 0].reshape(-1, 3, t).sum(0)
    columns = ["view", "centre", "radius", "periods", "exact", "size", "size1", "matching"]
    columns += [f"{k}{i}" for k in ("exact", "hits") for i in range(1, 10)]
    columns += [
        "opposite_pairs",
        "height_pair",
        "cycle_polar_edges",
        "cycle_true_edges",
        "polar_true_edges",
    ]
    csv_file("views.csv", columns, table_rows(names, groups), write)
    refinement = coarse_test(coarse, groups, p)
    print("Refinement", refinement, flush=True)
    lookup = paired(a, p)
    pairs = agreement(groups[1], lookup)
    mistaken = false_example(pairs, lookup)
    print("Agreement errors", len(mistaken), flush=True)
    anchors = {"sitnikov": all_anchors(groups[1], lookup, 576)}
    newname, newgroups, q, b = catalogue(fresh)
    new = newgroups[0]
    views["fresh"] = structure(new)
    views["fresh"]["by_radius_and_time"] = new[:, 0].reshape(-1, 3, 4).sum(0)
    anchors["fresh"] = all_anchors(new, paired(b, q), 0)
    print("Fresh cases", views["fresh"], flush=True)
    csv_file("fresh.csv", columns, table_rows(newname, newgroups), write)
    csv_file(
        "centres.csv",
        ["centre", "eccentricity", "phase", "height", "speed"],
        ([i, *row] for i, row in enumerate(b["grid"])),
        write,
    )
    q.close()
    b.close()
    assert np.all(groups[0][:, 0])
    # Cache the anonymous early partitions aligned by row ID to later outcomes.
    early = [lookup(i) for i in range(576)]
    # The initial deployment candidate shares the exact same front end.
    read = Reader().read
    original = trained(revised=False)
    for x, st in early:
        initial = x[st == 0]
        out, st0 = read(original, bits=initial)
        assert not st0.any() and np.array_equal(expand(out, 512), initial)
    print(
        "Original candidate stopped after the first bank in all",
        len(early),
        "early views.",
        flush=True,
    )
    matched = a["matched"]
    p.close()
    a.close()
    by_seed = []
    for seed in range(953808, 953818):
        primary = seed == 953808
        y = forecasts(matched, early.__getitem__, seed=seed, validate=primary)
        summary = summarize(y)
        if primary:
            prediction = summary
            csv_file(
                "prediction.csv",
                ["centre", "radius", "periods", *PREDICT],
                (
                    [i // 3, RADII[i % 3], t, *v]
                    for i, values in enumerate(y)
                    for t, v in zip(T, values, strict=True)
                ),
                write,
            )
        by_seed.append(
            dict(
                seed=seed,
                **{
                    k: summary[k]
                    for k in [
                        "random",
                        "first",
                        "two",
                        "full",
                        "wins",
                        "losses",
                        "extra_wins",
                        "extra_losses",
                        "mean_gain_excluding_centre_184",
                    ]
                },
            )
        )
    print("Forecast", by_seed[0], flush=True)
    report = {
        "controls": controls.run(),
        "views": views,
        "comparison_of_resolutions": refinement,
        "pairs": pairs,
        "wrong_agreement": mistaken,
        "false_positives_by_anchor": anchors,
        "prediction_columns": PREDICT,
        "forecast": prediction,
        "calibration_repeats": by_seed,
    }
    save("summary.json", report, write)
    diagram = ROOT / "opposites.svg"
    if write:
        diagram.write_text(render())
    else:
        assert render() == diagram.read_text()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument(
        "--write", action="store_true", help="Replace the stored weights, tables and summaries"
    )
    args = p.parse_args()
    if args.jobs < 1 or not __debug__:
        p.error("Use a positive job count and enable Python assertions")
    DATA.mkdir(exist_ok=True)
    retrain(args.write)
    with tempfile.TemporaryDirectory() as base:
        main, coarse = Path(base) / "primary", Path(base) / "coarse"
        fresh = Path(base) / "fresh"
        generate(main, args.jobs)
        generate(coarse, args.jobs, "--coarse")
        generate(fresh, args.jobs, "--fresh")
        analyse(main, coarse, fresh, args.write)
    print(
        "Results saved"
        if args.write
        else "Replay matches the archived networks, scores and controls."
    )


if __name__ == "__main__":
    main()
