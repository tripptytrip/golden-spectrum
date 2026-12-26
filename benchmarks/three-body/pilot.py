"""Rebuild the equal-mass three-body pilot. No training or network downloads."""

import argparse
import io
import json
import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "learned-influence" / "data"
LEVEL = np.indices((4,) * 4).reshape(4, -1).T
BINS = (LEVEL[:, :, None] == np.arange(4)).reshape(256, 16).astype(int)
HORIZONS = np.array([0.25, 0.5, 1.0, 2.0])
N = 12288


def simulate(jobs):
    checks = []
    previous = None
    with tempfile.TemporaryDirectory() as work:
        solver = Path(work) / "orbits"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++17",
                "-ffp-contract=off",
                "-fopenmp",
                str(HERE / "orbits.cpp"),
                "-o",
                str(solver),
            ],
            check=True,
        )
        for n in (N // 4, N // 2, N):
            raw = subprocess.check_output(
                [solver, str(n)], env={**os.environ, "OMP_NUM_THREADS": str(jobs)}
            )
            f = io.BytesIO(raw)
            curve = np.loadtxt(f, max_rows=385).reshape(-1, 6, 2)
            rows = np.loadtxt(f)
            assert rows.shape == (48 * 256, 4) and np.isfinite(rows).all()
            ticks = rows[:, 0].reshape(48, 256).astype(int)
            assert (ticks > 0).sum() == np.count_nonzero(rows[:, 3] <= 0)
            hits = labels(ticks, n)
            reflected = hits.reshape(4, 48, 4, 4, 4, 4)[:, 24:, :, ::-1, :, ::-1]
            assert np.array_equal(reflected.reshape(4, 24, 256), hits[:, :24])
            if previous is not None:
                assert np.array_equal(hits, previous), "horizon labels changed with resolution"
            previous = hits
            positions, velocities = curve[:, :3], curve[:, 3:]
            d = np.linalg.norm(positions - np.roll(positions, 1, axis=1), axis=2)
            e = 0.5 * (velocities**2).sum((1, 2)) - (1 / d).sum(1)
            closure = np.linalg.norm(positions[-1] - positions[0], axis=1).max()
            assert closure < 1e-6 and d.min() > 0.60
            checks.append(
                {
                    "steps_per_period": n,
                    "closure": closure,
                    "ref_min": d.min(),
                    "reference_energy_drift": np.ptp(e),
                    "max_energy_drift": rows[:, 1].max(),
                    "max_angular_momentum_drift": rows[:, 2].max(),
                    "least_clearance_of_nonhits": rows[rows[:, 0] == 0, 3].min(),
                }
            )
    return ticks[:24], curve[:, :3], checks


def labels(ticks, n=N):
    return ((ticks > 0) & (ticks <= n * HORIZONS[:, None, None])).astype(int)


def learned_curves():
    # Each frozen fit pools the unknown rows, then applies a 13-knot readout.
    fits = json.loads((PRIOR / "discrete.json").read_text())
    curves = {}
    for mode, scale in [("one", 2), ("two", 4)]:
        ys = []
        for row in fits:
            if row["mode"] == mode:
                (copy_known, copy_unknown), values, (s0, s1) = row["params"]
                assert (copy_known, copy_unknown) == (1, 0)
                a, b = np.array(values).T
                ys.append(scale * (b - a) / (s0 - s1))
        assert np.shape(ys) == (10, 13)
        curves[mode] = np.mean(ys, axis=0)
    return curves


def predicted(p, curve):
    return np.interp(p, np.arange(13) / 12, curve)


def exact(p, mode):
    return 2 * np.minimum(p, 1 - p) if mode == "one" else 4 * p * (1 - p)


def choices(residual):
    tie = residual <= residual.min(-1, keepdims=True) + 1e-12
    return tie / tie.sum(-1, keepdims=True)


def risk(p, q, mode):
    # p is estimated using simulator examples. q is the held-out positive rate.
    if mode == "one":
        return np.where(p >= 0.5, 1 - q, q)
    return 4 * (q * (1 - p) ** 2 + (1 - q) * p**2)


def complete(y, mode, curve):
    totals = y.sum(-1)
    counts = (y @ BINS).reshape(4, 24, 4, 4)
    p = counts / 64
    base = exact(totals / 256, mode)
    residual = exact(p, mode).mean(-1)
    learned = predicted(p, curve).mean(-1)
    shaped = y.reshape(4, 24, 4, 4, 4, 4)
    last = np.stack(
        [exact(shaped.mean(axis=j), mode).mean(axis=(2, 3, 4)) for j in range(2, 6)], -1
    )
    f, l = choices(residual), choices(-last)
    gain = base[..., None] - residual
    assert gain.min() >= -1e-12
    assert np.all(counts.sum(-1) == totals[:, :, None])
    return {
        "event_counts": totals,
        "by_level": counts,
        "first_gain": gain,
        "last_gain": last,
        "best_first": f,
        "best_last": l,
        "disjoint_first_last": ((f * l).sum(-1) == 0).sum(1),
        "strict_horizon_switches": int(
            np.count_nonzero(
                ((f[0] * f[1]).sum(-1) == 0) & (f[0].max(-1) == 1) & (f[1].max(-1) == 1)
            )
        ),
        "learned_regret": (choices(learned) * (residual - residual.min(-1, keepdims=True))).sum(
            -1
        ),
        "hindsight_best_risk": residual.min(-1).mean() / (2 if mode == "one" else 1),
    }


def blocks():
    # Each combination of three levels appears exactly once per block.
    rng = np.random.default_rng(260326)
    masks = []
    for _ in range(16):
        group = sum(rng.permutation(4)[column] for column in LEVEL.T) % 4
        masks.extend(group == i for i in range(4))
    masks = np.array(masks, dtype=int)
    assert np.all(masks @ BINS == 16) and np.all(masks.sum(0) == 16)
    for i in range(1, 5):
        assert np.all(masks.reshape(64, 4, 4, 4, 4).sum(i) == 1)
    return masks


def partial(y, mode, curve):
    m = blocks()
    # Dimensions are split, horizon, photograph, state. Select using examples only.
    known = y[None, ...] * m[:, None, None, :]
    p = (known @ BINS).reshape(64, 4, 24, 4, 4) / 16
    p0 = known.sum(-1) / 64
    analytic = choices(exact(p, mode).mean(-1))
    frozen = choices(predicted(p, curve).mean(-1))
    # Test outcomes enter only here. Each test bin contains exactly 48 states.
    test = y[None, ...] * (1 - m[:, None, None, :])
    q = (test @ BINS).reshape(64, 4, 24, 4, 4) / 48
    q0 = test.sum(-1) / 192
    assert np.allclose(p.mean(-1), p0[..., None])
    assert np.allclose(q.mean(-1), q0[..., None])
    per_axis = risk(p, q, mode).mean(-1)
    scores = {
        "no_reading": risk(p0, q0, mode),
        "random": per_axis.mean(-1),
        "analytic": (analytic * per_axis).sum(-1),
        "frozen": (frozen * per_axis).sum(-1),
    }
    fixed = per_axis.mean((0, 1, 2))
    scores["fixed"] = per_axis[..., fixed.argmin()]
    best_at_horizon = per_axis.mean((0, 2)).min(-1)
    return {
        # Risk is error rate for one guess, four times Brier loss for two tickets.
        "risk": {k: v.mean() for k, v in scores.items()},
        "by_horizon": {k: v.mean((0, 2)) for k, v in scores.items()},
        "fixed_risks": fixed,
        "best_fixed_per_horizon": best_at_horizon,
        "by_phase_and_horizon": {k: v.mean(0) for k, v in scores.items()},
        "choice_share": frozen.mean(0),
        "frozen_vs_direct_same_choice": int(np.all(frozen == analytic, axis=-1).sum()),
        "selection_count": int(np.prod(frozen.shape[:-1])),
        "split_range_frozen_minus_fixed": [
            op((scores["frozen"] - scores["fixed"]).mean((1, 2))) for op in (np.min, np.max)
        ],
        "splits_beating_fixed": int(
            ((scores["frozen"] - scores["fixed"]).mean((1, 2)) < 0).sum()
        ),
    }


def assess(ticks):
    y = labels(ticks)
    return {
        mode: {"complete": complete(y, mode, curve), "partial": partial(y, mode, curve)}
        for mode, curve in learned_curves().items()
    }


def plain(obj):
    if isinstance(obj, dict):
        return {k: plain(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [plain(v) for v in obj]
    if isinstance(obj, (np.ndarray, np.number)):
        return plain(obj.tolist())
    if isinstance(obj, float):
        return float(f"{obj:.12g}")
    return obj


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--rebuild", action="store_true", help="write a new snapshot")
    parser.add_argument("--saved", action="store_true", help="skip C++ and replay saved labels")
    args = parser.parse_args()
    if args.saved and args.rebuild:
        parser.error("--saved and --rebuild are incompatible")
    dest = HERE / "data"
    if args.saved:
        ticks = np.loadtxt(dest / "ticks.csv", delimiter=",", dtype=int)
    else:
        ticks, path, checks = simulate(args.jobs)
        print(json.dumps(plain(checks)))
    report = plain(assess(ticks))
    for mode, study in report.items():
        print(
            mode,
            {
                k: v
                for k, v in study["partial"].items()
                if k not in ("by_phase_and_horizon", "choice_share")
            },
        )
        print(
            "Complete grid",
            {
                k: v
                for k, v in study["complete"].items()
                if k
                not in (
                    "event_counts",
                    "by_level",
                    "first_gain",
                    "last_gain",
                    "best_first",
                    "best_last",
                    "learned_regret",
                )
            },
        )
        print(
            "Nonzero complete-grid regret",
            np.count_nonzero(study["complete"]["learned_regret"]),
        )
    if args.rebuild:
        dest.mkdir(exist_ok=True)
        np.savetxt(dest / "ticks.csv", ticks, delimiter=",", fmt="%d")
        np.savetxt(dest / "reference.csv", path.reshape(-1, 6), delimiter=",", fmt="%.12g")
        for name, record in (("results", report), ("checks", plain(checks))):
            (dest / (name + ".json")).write_text(
                json.dumps(record, separators=(",", ":")) + "\n"
            )
    else:
        assert report == json.loads((dest / "results.json").read_text())
        if not args.saved:
            assert np.array_equal(
                ticks, np.loadtxt(dest / "ticks.csv", delimiter=",", dtype=int)
            )
            assert np.allclose(
                path.reshape(-1, 6),
                np.loadtxt(dest / "reference.csv", delimiter=","),
                rtol=0,
                atol=1e-8,
            )
        print("All scores agree with the saved study.")


if __name__ == "__main__":
    main()
