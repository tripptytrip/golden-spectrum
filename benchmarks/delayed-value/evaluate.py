"""Frozen policy tests. Only the evaluator has access to population laws."""

import argparse
import json
from math import comb
from pathlib import Path

import numpy as np

from policy import masked, softmax
from tasks import amplitude, calibrate, layouts
from train import ROOT, SEEDS

SIZES = (3, 4, 5, 6, 8, 12, 16)
REPS = 128


def weights(folder):
    records = [json.loads((folder / f"fit-{s}.json").read_text()) for s in SEEDS]
    trained = np.array([r["weights"] for r in records])
    initial = np.array([r["initial"] for r in records])
    nobias = trained.copy()
    nobias[:, 1] = 0
    return trained, initial, nobias


def optimum(n, family):
    q = n - 1
    value = 0.5 if family == "route" else amplitude(n, family) / (2 * q)
    return dict(
        adaptive=0.5 + value,
        fixed=0.5 + value / q,
        uniform_first_oracle_second=0.5 + 2 * value / n,
        random_pair=0.5 + value * (2 / (q * n) if family == "route" else 1 / q),
    )


def select(logits):
    # Treat numerical differences up to 1e-11 as ties. The population checks
    # below also use the exact piecewise-linear formula with rational weights.
    ties = logits >= logits.max(axis=-1, keepdims=True) - 1e-11
    return ties / ties.sum(axis=-1, keepdims=True)


def criterion(first, second, truth, root):
    """Exact integration over both reports conditional on this calibration."""
    after = select(second)
    hit = (after * truth).sum(axis=-1).mean(axis=-1)
    before = select(first)
    root_rate = before[np.arange(len(root)), root]
    return np.stack((root_rate, 0.5 + 0.5 * (before * hit).sum(axis=-1)), axis=-1)


def policies(x, t, root, fits):
    # Conditional expected sign of a correct guess, using the supplied majority rule.
    achieved = (np.sign(x) * t).mean(axis=-1)
    greedy = masked(np.abs(x).mean(axis=-1))
    yield "empirical", criterion(greedy.max(axis=-1).mean(axis=-1), greedy, achieved, root)
    # Evaluate the same cell transform on each distinct value once.
    values, inverse = np.unique(x, return_inverse=True)
    ix = inverse.ravel()
    for name, matrices in zip(("fit", "initial", "zero_bias"), fits, strict=True):
        for s, w in zip(SEEDS, matrices, strict=True):
            transform = np.maximum(0, values[:, None] * w[0] + w[1]) @ w[2:].T
            u, a, v = (transform[ix].reshape(*x.shape, 3).mean(axis=-2)).transpose(4, 0, 1, 2, 3)
            second = masked(v)
            first = (softmax(masked(a)) * u).sum(axis=-1).mean(axis=-1)
            yield name + str(s), criterion(first, second, achieved, root)
            if name == "fit":
                # Collapse answers before choosing partners. Keep the real second policy.
                fixed = softmax(masked(a.mean(axis=2, keepdims=True))) * u.mean(
                    axis=2, keepdims=True
                )
                yield (
                    "collapse" + str(s),
                    criterion(fixed[:, :, 0].sum(axis=-1), second, achieved, root),
                )


def moments(entries):
    # Cluster over calibration layouts, treating the five fits as fixed policies.
    out = {}
    for key, v in entries.items():
        data = v.mean(axis=0)
        se = v.std(axis=0, ddof=1) / np.sqrt(len(v)) if len(v) > 1 else [0.0, 0.0]
        out[key] = dict(root=float(data[0]), accuracy=float(data[1]), se=float(se[1]))
    return out


def test(fits, n, family, depth, reps=REPS):
    seed = 46000 + int(family == "equal") * 1000000 + n * 10000 + depth
    rng = np.random.default_rng(seed)
    r = 2 * (n - 1)
    batch = min(16, max(1, 400000 // (n * r) ** 2))
    # One exact layout is sufficient by permutation equivariance.
    reps = reps if depth else 1
    groups = {}
    for start in range(0, reps, batch):
        t, root = layouts(rng, min(batch, reps - start), n, family)
        x = calibrate(rng, t, depth) if depth else t
        for name, v in policies(x, t, root, fits):
            groups.setdefault(name, []).append(v)
    arr = {k: np.concatenate(v) for k, v in groups.items()}
    for k in ("fit", "initial", "collapse", "zero_bias"):
        arr[k] = np.mean([arr[k + str(s)] for s in SEEDS], axis=0)
    bounds = optimum(n, family)
    assert all(np.all(v[:, 1] <= bounds["adaptive"] + 1e-11) for v in arr.values())
    if not depth:
        assert abs(arr["empirical"][0, 1] - bounds["adaptive"]) < 1e-11
        if family == "equal":
            assert abs(arr["collapse"][0, 0] - 1 / n) < 1e-11
    dif = arr["fit"][:, 1] - arr["empirical"][:, 1]
    return dict(
        n=n,
        family=family,
        seed=seed,
        layouts=reps,
        depth=depth,
        labels_per_layout=comb(n, 2) * r * r * depth,
        bounds=bounds,
        policies=moments(arr),
        paired_fit_minus_empirical=dict(
            mean=float(dif.mean()), se=float(dif.std(ddof=1) / np.sqrt(reps)) if reps > 1 else 0.0
        ),
    )


def suite(folder):
    fits = weights(folder)
    for family in ("route", "equal"):
        for n in SIZES:
            depths = (
                [0, 1, 8, 32]
                if family == "route"
                else [0, 8, 128, 2048]
                if n <= 6 and n != 5
                else [0]
            )
            for d in depths:
                row = test(fits, n, family, d)
                print(
                    family,
                    n,
                    d,
                    *(
                        f"{key} {row['policies'][key]['root']:.4f}/{row['policies'][key]['accuracy']:.6f}"
                        for key in ("fit", "empirical", "collapse", "zero_bias")
                    ),
                    flush=True,
                )
                yield row


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT / "data")
    args = p.parse_args()
    results = list(suite(args.out))
    (args.out / "scores.json").write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")
