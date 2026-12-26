"""Regenerate all rings, test the forecasts and compare the archived evidence."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import argparse
import csv
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from source import HERE, PREVIOUS, generate, physics

# isort: split
from compare import Observer

from experiments import certificate, phase_rows, quality, read
from route import route_rows
from survival import brute, opened, repeats, shortcut, verify

DATA = HERE / "data"


def save(name, rows, write):
    path = DATA / (name + ".csv")
    fields = list(dict.fromkeys(k for q in rows for k in q))
    if write:
        with path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    else:
        with path.open() as f:
            for i, (q, old) in enumerate(zip(rows, csv.DictReader(f), strict=True)):
                assert set(old) == set(fields)
                for k in fields:
                    val = q.get(k, "")
                    if isinstance(val, (float, np.floating)):
                        assert np.isclose(val, float(old[k]), rtol=1.0e-6, atol=2.0e-12), (
                            name,
                            i,
                            k,
                            val,
                            old[k],
                        )
                    else:
                        assert str(val) == old[k], (name, i, k, val, old[k])


def check_previous():
    counts = Counter()
    with (HERE.parent / "one-survivor/data/orders.csv").open() as f:
        for row in csv.DictReader(f):
            c = opened(np.fromstring(row["cycle"], sep=" ", dtype=int))
            if c is None:
                counts["outside"] += 1
                continue
            d, mid = repeats(c)
            verify(c, d, mid, brute(c))
            counts["mixed" if shortcut(d) is None else "single"] += 1
    assert counts == {"single": 470, "mixed": 2, "outside": 1}, counts
    print("Earlier orders", counts, flush=True)


def panel(obs, name, raw, rr, y, jobs):
    views = []
    orders = []
    interpolated = []
    phases = []
    shifts = 8 if name == "rotation" else 1
    for n in [512] if name == "new" else [128, 256, 512]:
        primary = n == 512 and name != "probe"
        step = y.shape[-2] // n
        groups = defaultdict(list)
        for s in range(shifts):
            offset = s / shifts
            rings = y[:, :, :, int(step * offset) :: step]

            def case(key, n=n, s=s, rings=rings, primary=primary, offset=offset):
                i, k, h = key
                meta = {
                    "panel": name,
                    "n": n,
                    "centre": i,
                    "radius": rr[k],
                    "periods": physics.simulate.STOPS[h],
                    "eighth": s,
                }
                z = rings[i, k, h]
                seed = raw[i, h]
                typ, c, pred = read(obs, z, primary and s == 0)
                score = quality(seed, rr[k], z, offset, c) if typ == 2 else None
                curve = None
                if pred:
                    check = certificate(seed, z, c) if typ == 2 else {}
                    curve = dict(**meta, actual=typ, **pred, **check)
                view = dict(**meta, actual=typ, eligible=int(score is not None))
                return key, view, score, curve

            with ThreadPoolExecutor(jobs) as pool:
                for key, view, score, curve in pool.map(case, np.ndindex(y.shape[:3])):
                    views.append(view)
                    if score is not None:
                        orders.append(dict(**view, **score))
                        groups[key].append(score)
                    if curve is not None:
                        interpolated.append(curve)
        if shifts > 1:
            for (i, k, h), group in groups.items():
                if len(group) != shifts:
                    continue
                meta = {"n": n, "centre": i, "radius": rr[k], "periods": physics.simulate.STOPS[h]}
                for result in phase_rows(group, raw[i, h], rr[k], n):
                    phases.append(dict(**meta, **result))
        print(
            name,
            n,
            Counter(q["actual"] for q in views if q["n"] == n),
            sum(q["n"] == n for q in orders),
            flush=True,
        )
    return views, orders, interpolated, phases


def run(jobs, write):
    DATA.mkdir(exist_ok=True)
    obs = Observer()
    check_previous()
    reports = {k: [] for k in ["views", "orders", "sparse", "rotation", "routing"]}
    for name in ["new", "rotation", "probe", "blind", "stress"]:
        raw, rr, y = generate(name, jobs)
        if name not in ("blind", "stress"):
            tables = panel(obs, name, raw, rr, y, jobs)
            for key, table in zip(list(reports)[:4], tables, strict=True):
                reports[key].extend(table)
        if name in ("blind", "stress", "probe"):
            result = route_rows(obs, name, raw, rr, y, jobs)
            print("Anonymous", name, Counter(r["result"] for r in result), flush=True)
            reports["routing"].extend(result)
    with (PREVIOUS / "data/predictions.csv").open() as f:
        ref = [r for r in csv.DictReader(f) if r["sample"] == "new" and int(r["n"]) == 512]
    dev = [v for v in reports["views"] if v["panel"] == "new"]
    for a, b in zip(dev, ref, strict=True):
        for k in ["centre", "radius", "periods", "actual"]:
            assert a[k] == float(b[k])
    for name, rows in reports.items():
        save(name, rows, write)
    print("Stored results." if write else "All archived results reproduced.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=12)
    parser.add_argument("--write", action="store_true")
    a = parser.parse_args()
    if not __debug__ or a.jobs < 1:
        parser.error("Enable assertions and use a positive job count.")
    run(a.jobs, a.write)
