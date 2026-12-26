"""Choose line, optional reference and challenging histories before scoring."""

import argparse
import csv
from dataclasses import dataclass

import numpy as np

from model import (
    DATA,
    KNOWN,
    blocks,
    extremes,
    inputs,
    keys,
    labels,
    offsets,
    optimal,
    pooled,
    radius,
    response,
    simulate,
    split,
)


@dataclass
class Rule:
    margin: float
    cut: float
    ref: int = -1
    gain: float = 0.0

    def store(self, row, name):
        for key, value in vars(self).items():
            row[name + "_" + key] = value

    @classmethod
    def read(cls, row, name):
        return cls(*[row[name + "_" + key] for key in ("margin", "cut", "ref", "gain")])

    def score(self, y, yes, no, h=None):
        """Signed allowance for independent target and reference errors."""
        scale = 1.0 - abs(self.gain)
        threshold = self.cut
        if self.ref >= 0:
            if h is None:
                h = y
            threshold = threshold + self.gain * h[:, self.ref]
        return np.minimum(
            scale * y[:, yes].min(axis=1) - threshold, threshold - scale * y[:, no].max(axis=1)
        )


def fixed(lo, hi):
    a, b = max(lo), min(hi)
    return Rule((b - a) * 0.5, (b + a) * 0.5)


def affine(lo, hi, z):
    label, gap, gain, cut = optimal(lo, hi, z)
    return Rule(gap, cut, label, gain)


def ranges(y, lo, hi):
    return (lo[:, None] - y).max(axis=0), (hi[:, None] - y).min(axis=0)


def anchor(low, high, j=None):
    # Unit subtraction. Divide both sides by two so that margin is in units
    # of the common error radius on the target and on the reference.
    if j is None:
        best = (high - low).max()
        j = int(np.flatnonzero(high - low >= best - 1.0e-14)[0])
    return Rule((high[j] - low[j]) * 0.25, (high[j] + low[j]) * 0.25, int(j), 0.5)


def worst(y, dx, yes, no, rule):
    """Least signed clearance in the linear response class and attaining signs."""
    x = y.copy()
    if rule.ref >= 0:
        assert rule.gain == 0.5
        x = (x - y[rule.ref]) * 0.5
        dx = (dx - dx[rule.ref]) * 0.5
    uncertainty = np.abs(dx).sum(axis=1)
    signed = x - rule.cut
    signed[no] *= -1
    score = signed - uncertainty
    victim = int(score.argmin())
    direction = -1 if victim in yes else 1
    bad = np.where(direction * dx[victim] >= 0, 1, -1)
    # Bit i describes quarter i. Missing high bits do not extend the deadline.
    bits = int((bad > 0) @ (1 << np.arange(len(bad), dtype=np.int64)))
    return float(score[victim]), victim, bits


def sign_vector(code, t):
    return 2 * ((int(code) >> np.arange(4 * t, dtype=np.int64)) & 1) - 1


def plan(row, z, maps, s, delta):
    r, w = radius(z[0], s)
    row.update(start=s, nominal=r, nz=w[0], nv=w[1])
    if r <= 0:
        return row
    yes, no = split(z.shape[1], s)
    budget = 0.25 * r
    y = z @ w
    lo, hi = extremes(z, s, w)
    assert abs(r - (hi[0] - lo[0]) * 0.5) < 5.0e-11
    orig = (lo[0] + hi[0]) * 0.5
    row.update(
        ncut=orig,
        absolute=r - np.linalg.norm(z - z[0], axis=2).max(),
        shifted=r
        - np.linalg.norm((z - z[0]) - (z - z[0]).mean(axis=1, keepdims=True), axis=2).max(),
        unchanged=min(min(hi) - orig, orig - max(lo)),
        same_axis=(hi - lo).min() * 0.5,
        best_per_model=min(radius(x, s)[0] for x in z),
        recenter=fixed(lo, hi).margin,
    )
    common, wp = pooled(z, s)
    if common > 0:
        l, h = extremes(z, s, wp)
        universal = fixed(l, h)
        assert abs(common - universal.margin) < 5.0e-11
    else:
        wp = w
        l, h = lo, hi
        universal = fixed(l, h)
        assert universal.margin < 1.0e-11
    row.update(common=common, pz=wp[0], pv=wp[1], pcut=universal.cut)
    low, high = ranges(y, lo, hi)
    five = anchor(*ranges(y[:5], lo[:5], hi[:5]))
    one = anchor(low, high)
    raw = affine(lo, hi, z)
    free = affine(lo, hi, y)
    first = int(yes[y[0, yes].argmin()])
    control = anchor(low, high, first)
    for key, method in [
        ("five", five),
        ("one", one),
        ("raw", raw),
        ("free", free),
        ("control", control),
    ]:
        method.store(row, key)
        values = method.score(y, yes, no, z.reshape(len(z), -1) if key == "raw" else None)
        assert abs(min(values[:5] if key == "five" else values) - method.margin) < 1.0e-10
    assert free.margin >= one.margin - 1.0e-10
    row["stable"] = int(
        max(y[:, first] - hi) < 1.0e-11 or max(lo - y[:, no[y[0, no].argmax()]]) < 1.0e-11
    )
    row["ref_shift"] = np.ptp(y[:, one.ref])
    row["ref_error"] = np.max(np.abs(y[:, one.ref] - y[0, one.ref]))
    row["ref_extreme"] = int(one.ref == first or one.ref == int(no[y[0, no].argmax()]))

    # One sensitivity for each quarter of the history, including the allowance.
    dx = delta * response(maps, w)
    q = z[0] @ wp
    dq = delta * response(maps, wp) if common > 0 else dx
    spread = np.abs(dq).sum(axis=1)
    steady = fixed([max(l), max((q + spread)[no])], [min(h), min((q - spread)[yes])])
    row.update(steady=steady.margin, scut=steady.cut)
    time_low, time_high = offsets(y[0], dx, s)
    timed = anchor(np.maximum(low, time_low), np.minimum(high, time_high))
    timed.store(row, "timed")
    # A common rule takes priority if it meets the requested tolerance.
    for name, base, ref in [("plain", universal, one), ("guard", steady, timed)]:
        use_common = base.margin > budget
        choice = base if use_common else ref
        clearance, victim, code = worst(
            q if use_common else y[0], dq if use_common else dx, yes, no, choice
        )
        if name == "guard":
            assert clearance >= choice.margin - 1.0e-10
        row[name] = 0 if use_common else (1 if choice.margin > budget else -1)
        row[name + "_margin"] = choice.margin
        row[name + "_time"] = clearance
        row[name + "_victim"] = victim
        row[name + "_bits"] = code
    # Compare with the response if the target and reference had unrelated histories.
    for key, method in [("one", one), ("timed", timed)]:
        j = method.ref
        sp = np.abs(dx).sum(axis=1)
        uncorr = sp + sp[j]
        yh = y[0] - y[0, j]
        row[key + "_independent"] = min(
            (yh - uncorr)[yes].min() / 2 - method.cut, method.cut - (yh + uncorr)[no].max() / 2
        )
        row[key + "_shared"] = worst(y[0], dx, yes, no, method)[0]
    return row


def forecast(cfg, levels, jobs=14, steps=1024):
    maps = blocks(cfg, steps, jobs)
    starts = None
    for ppm in levels:
        delta = ppm * 1.0e-6
        rings = simulate(cfg, KNOWN, delta, steps, jobs)
        if starts is None:
            starts = labels(cfg, rings[:, 0], jobs, steps)
        rows = []
        for j, (meta, cloud, s) in enumerate(zip(keys(cfg), rings, starts, strict=True)):
            rows.append(
                plan(dict(meta, ppm=ppm), cloud, maps[j // 4, : 4 * meta["periods"]], s, delta)
            )
        yield ppm, rows


def read_rows(path):
    with path.open() as f:
        return [
            {k: float(v) if any(x in v for x in ".Ee") else int(v) for k, v in q.items() if v != ""}
            for q in csv.DictReader(f)
        ]


def record(path, rows, write):
    if write:
        path.parent.mkdir(exist_ok=True)
        fields = dict.fromkeys(k for q in rows for k in q)
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(fields), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    else:
        for j, (a, b) in enumerate(zip(rows, read_rows(path), strict=True)):
            assert a.keys() == b.keys(), (path, j)
            for key, value in a.items():
                if isinstance(value, (np.floating, float)):
                    assert abs(value - b[key]) <= 2.0e-11 + 2.0e-7 * abs(value), (
                        path,
                        j,
                        key,
                        value,
                        b[key],
                    )
                else:
                    assert value == b[key], (path, j, key, value, b[key])
    print(path.name, len(rows), "rows", flush=True)


def arguments():
    cli = argparse.ArgumentParser()
    cli.add_argument(
        "--panels",
        nargs="+",
        default=["pilot", "stress", "new", "wide"],
        choices=["pilot", "stress", "new", "wide"],
    )
    cli.add_argument("--levels", type=int, nargs="+", default=[1000, 100])
    cli.add_argument("--jobs", type=int, default=14)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if not __debug__ or args.jobs < 1 or not all(1 <= k <= 1000 for k in args.levels):
        cli.error("Use a positive job count, 1 to 1000 ppm and enable assertions.")
    return args


if __name__ == "__main__":
    args = arguments()
    for tag in args.panels:
        for ppm, rows in forecast(inputs(tag), args.levels, args.jobs):
            record(DATA / f"{tag}-{ppm}-plans.csv", rows, args.write)
