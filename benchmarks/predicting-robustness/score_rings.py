"""Render the reference rings after reading the stored predictions. Do not refit."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import argparse
import csv
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from physical import margin, rays
from predict import DATA, STOPS, inputs, physics, scales, store_rows

# isort: split
from compare import Observer
from survival import brute, opened, repeats, verify


def gap(z, order):
    m = len(z) // 2
    val, axis = margin(z, order[:m], order[m:])
    # Check that the primal witness from the closest hull points also gives
    # the claimed dual gap on all original points.
    if val:
        dots = (z - z[0]) @ axis
        dual = 0.5 * (np.min(dots[order[:m]]) - np.max(dots[order[m:]]))
        assert abs(dual - val) < 5e-12 + 1e-7 * val, (val, dual)
    return val


def labelled(z, right, c):
    n = len(z)
    m = n // 2
    d, mid = repeats(c)
    found = brute(c)
    mask, last = verify(c, d, mid, found)
    common = {w: v for w, b, _, v in found if b == w // 2 and w >= 2}
    cache = {0: gap(z, c)}

    def parent(k):
        if k not in cache:
            cache[k] = gap(z, np.roll(c, -k))
        return cache[k]

    half = int((mid[m - 1] - m + 1) // 2 % m)
    assert cache[0] > 0
    assert abs(gap(z, (np.arange(n) + half) % n) - cache[0]) < 1.0e-10
    layers = []
    for h in scales(n):
        if mask & h:
            ks = np.arange(h, m, 2 * h)
            # Verify that the proposed parents really reproduce the same partition,
            # with one overall complement allowed.
            wave = np.zeros(n, dtype=bool)
            for k in ks:
                wave ^= (np.arange(n) - k) % n < m
            phase = common[2 * h]
            correct = (c - phase) % (2 * h) < h
            assert np.all(wave == correct) or np.all(wave != correct)
            values = np.array([parent(k) for k in ks])
            low = float(values.min())
            assert low > 0
            limiting = int(ks[values.argmin()])
            outer = float(min(values[0], values[-1]))
        else:
            phase, low, limiting, outer = -1, 0.0, -1, 0.0
        layers.append(dict(right, h=h, phase=phase, margin=low, limiting=limiting, outer=outer))
    final = next((q for w, _, _, q in found if w == 1), -1)
    global_min = min(map(parent, range(m))) if last else 0.0
    return {
        "phase": half,
        "margin": cache[0],
        "last_width": last,
        "last_phase": final,
        "last": global_min,
    }, layers


def evaluate(tag, reader, jobs):
    with (DATA / f"{tag}-halves.csv").open() as f:
        pred = list(csv.DictReader(f))
    with (DATA / f"{tag}-lower.csv").open() as f:
        lower = list(csv.DictReader(f))
    assert len(lower) == len(pred)
    grid, rr, n, offset = inputs(tag)
    y = physics.simulate.sitnikov(4096, n, jobs, grid, rr, shift=offset)[3]
    design = None
    if tag == "fresh":
        shifts = np.array([float(q["offset_design"]) for q in pred]).reshape(y.shape[:3])[:, 0]
        design = rays(grid, (np.arange(n) + shifts[:, :, None]) * (2 * np.pi / n), rr, 4096, jobs)

    def unit(it):
        row, (i, k, j) = it
        item = pred[row]
        meta = {"centre": i, "radius": rr[k], "periods": STOPS[j]}
        for key, value in meta.items():
            assert float(item[key]) == value == float(lower[row][key])
        z = y[i, k, j]
        code, info = reader.kind(z)
        order = opened(info[0]) if code == 2 else None
        mask = {"phase": -1, "margin": 0.0, "last_width": 0, "last_phase": -1, "last": 0.0}
        details = []
        if order is not None:
            mask, details = labelled(z, meta, order)
        tangent = gap(z, (int(item["tangent_phase"]) + np.arange(n)) % n)
        chosen = gap(z, (int(item["ten_phase"]) + np.arange(n)) % n)
        audit = float(lower[row]["lower"])
        rotated = -1.0
        if design is not None:
            label = int(np.ceil(float(item["fast"]) - n // 4 - float(item["offset_design"]))) % (
                n // 2
            )
            rotated = gap(design[i, j, k], (label + np.arange(n)) % n)
        return dict(
            **meta,
            code=code,
            eligible=int(order is not None),
            **mask,
            tangent=tangent,
            chosen=chosen,
            rotated=rotated,
            lower_change=audit - chosen,
        ), details

    scores = []
    labels = []
    with ThreadPoolExecutor(jobs) as pool:
        for row, layers in pool.map(unit, enumerate(np.ndindex(y.shape[:3]))):
            scores.append(row)
            labels.extend(layers)
    if tag == "development":
        with (DATA.parent.parent / "curvature-resolution/data/sparse.csv").open() as f:
            for q, prev in zip(scores, csv.DictReader(f), strict=True):
                assert int(prev["actual"]) == q["code"]
                assert (prev["recovered"] == "1") == bool(q["eligible"])
                if q["eligible"]:
                    assert abs(float(prev["radius_half"]) - q["margin"]) < 1e-11
    return scores, labels


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--jobs", type=int, default=12)
    cli.add_argument(
        "--panels",
        nargs="+",
        default=["development", "fresh", "wide", "check", "challenge"],
        choices=["development", "fresh", "wide", "check", "challenge"],
    )
    args = cli.parse_args()
    if not __debug__ or args.jobs <= 0:
        cli.error("Enable assertions and use positive job count.")
    observer = Observer()
    for tag in args.panels:
        scores, layers = evaluate(tag, observer, args.jobs)
        store_rows(DATA / f"{tag}-reference.csv", scores, args.write)
        store_rows(DATA / f"{tag}-parents.csv", layers, args.write)
        print(
            tag,
            Counter(q["code"] for q in scores),
            sum(q["eligible"] for q in scores),
            "eligible",
            flush=True,
        )
