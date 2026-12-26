"""Replay the four physical panels, measurement checks and forecasting comparisons."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import argparse
import csv
import json

import numpy as np

from compare import Observer, records, report
from physics import ROOT, cubic, panel, simulate
from value import experiment, summarize_value
from veto import HEADER, independent, summarize, veto_rows

DATA = ROOT / "data"


def plain(v):
    if isinstance(v, (float, np.floating)):
        return float(f"{float(v):.12g}")
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, list):
        return [plain(w) for w in v]
    if isinstance(v, dict):
        return {k: plain(w) for k, w in v.items()}
    return v


def check(x, y):
    if isinstance(x, dict):
        assert x.keys() == y.keys()
        for k, v in x.items():
            check(v, y[k])
    elif isinstance(x, list):
        assert len(x) == len(y)
        for a, b in zip(x, y, strict=True):
            check(a, b)
    elif isinstance(x, float):
        assert abs(x - float(y)) <= 1e-11 + 1e-7 * abs(x), (x, y)
    else:
        assert str(x) == str(y), (x, y)


def save(name, rows, write):
    path = DATA / f"{name}.csv"
    rows = plain(rows)
    if write:
        with path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    else:
        with path.open() as f:
            for i, (row, previous) in enumerate(zip(rows, csv.DictReader(f), strict=True)):
                try:
                    check(row, previous)
                except AssertionError as exc:
                    raise AssertionError((name, i, exc)) from exc


def old_reference(rows):
    previous = ROOT.parent / "hidden-directions/data"
    original = [
        q
        for source in ["views", "fresh"]
        for q in csv.DictReader((previous / f"{source}.csv").open())
        if q["view"] in ("sitnikov", "fresh")
    ]
    survivors = iter(csv.DictReader((ROOT.parent / "one-survivor/data/certificates.csv").open()))
    for current, q in zip(rows, original, strict=True):
        assert current["centre"] == int(q["centre"]) + (192 if q["view"] == "fresh" else 0)
        assert current["radius"] == float(q["radius"]) and current["periods"] == int(q["periods"])
        assert current["actual"] == (
            0 if int(q["exact"]) else 2 if int(q["cycle_true_edges"]) >= 0 else 1
        )
        if current["actual"] == 2:
            assert current["survivor"] == int(next(survivors)["true_start"])
    assert next(survivors, None) is None


def transitions(a, b):
    mat = np.zeros((3, 3), int)
    change = np.zeros((2, 2), int)
    for x, y in zip(a, b, strict=True):
        for k in ("centre", "radius", "periods"):
            assert x[k] == y[k]
        mat[x["actual"], y["actual"]] += 1
        change[int(x["actual"] != y["actual"]), int(x["shear"] != y["shear"])] += 1
    return {"actual": mat.tolist(), "change_vs_predicted": change.tolist()}


def run(jobs, write):
    observer = Observer()
    runs = []
    veto = []
    values = []
    centres = []
    summary = {"models": {}, "changes": {}, "anchors": {}, "forecast": {}}
    rng = np.random.default_rng(620311)
    for tag in ["new", "stress", "guard", "old"]:
        if tag == "guard":
            raw, y, rr = independent(jobs)
            n = y.shape[-2]
        else:
            grid, rr, n = panel(tag)
            raw = cubic(grid, jobs=jobs)
            _, J, _, y = simulate.sitnikov(4096, n, jobs, grid=grid, radii=rr)
            assert np.allclose(J.reshape(-1, 4, 4), raw[:, :, 2:6], atol=1e-11, rtol=1e-12)
            for i, (e, p, z, v) in enumerate(grid):
                centres.append({"sample": tag, "centre": i, "e": e, "phase": p, "z": z, "v": v})
            cuts = [(1, 0), (2, 0), (4, 0), (2, 1)] if tag == "new" else [(1, 0)]
            for step, first in cuts:
                offset = first / step
                key = f"{tag}_{n // step}" + ("_offset" if first else "")
                rows = records(tag, raw, y[:, :, :, first::step], rr, offset, observer, jobs)
                runs.extend(rows)
                scores = report(rows)
                summary["models"][key] = scores
                print("Predictions", key, scores["actual"], flush=True)
                if tag == "new":
                    if step == 1:
                        primary = rows
                    else:
                        summary["changes"][key + "_to_512"] = transitions(rows, primary)
                if tag == "old":
                    old_reference(rows)
        if tag != "old":
            tests = veto_rows(tag, raw, y, rr, observer, jobs)
            stats = summarize(tests)
            summary["anchors"][tag] = stats
            print("Anchor check", tag, stats, flush=True)
            veto.extend(dict(zip(HEADER, r, strict=True)) for r in tests)
            result = experiment(tag, raw, y, rr, observer, jobs, rng)
            summary["forecast"][tag] = summarize_value(result)
            values.extend(result)
    for name, rows in [
        ("centres", centres),
        ("predictions", runs),
        ("anchors", veto),
        ("value", values),
    ]:
        save(name, rows, write)
    target = DATA / "summary.json"
    if write:
        target.write_text(json.dumps(plain(summary), indent=2, allow_nan=False) + "\n")
    else:
        check(plain(summary), json.loads(target.read_text()))
    print("Saved study." if write else "Replay agrees with all stored results.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--write", action="store_true")
    a = parser.parse_args()
    if a.jobs < 1 or not __debug__:
        parser.error("Use a positive job count and enable assertions.")
    DATA.mkdir(exist_ok=True)
    run(a.jobs, a.write)
