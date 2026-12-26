"""Generate the tables and verify against the saved numerical study."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import argparse
import csv
import io
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from followup import (
    binary_gain,
    describe_witness,
    local_scores,
    neighbourhood,
    selector,
    witness,
)
from geometry import layers, reconstruct, statistics
from simulate import GRID, ROOT, STOPS, R, figure, rates, sitnikov

OUT = ROOT / "data"


def clean(value):
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, (np.ndarray, np.number)):
        return clean(value.tolist())
    if isinstance(value, float):
        assert np.isfinite(value)
        return float(f"{value:.11g}")
    return value


def ranks(sigma):
    # Ranks within each eccentricity. The first two centre groups coincide for e=0.
    order = np.argsort(sigma.reshape(4, 48), axis=1, kind="stable") + 48 * np.arange(4)[:, None]
    return [order[:, :12], order[:, -12:]]


def contrasts(r, bound):
    results = {}
    for t, deadline in enumerate(STOPS):
        results[deadline] = {}
        for label, group in zip(["low", "high"], ranks(r["sigma"][:, t])):
            ell = group[1:].ravel()
            safe = ell[bound[ell, t] <= 5]
            row = {
                k: r[k][ell, :, t].mean(0)
                for k in ["best", "fast", "regret", "odd", "fundamental", "random", "total"]
            }
            row.update(
                {
                    "indices": group,
                    "by_eccentricity": r["best"][group, :, t].mean(1),
                    "mean_growth": r["sigma"][ell, t].mean(),
                    "linear": r["linear"][ell, t].mean(),
                    "mean_absolute_gain": (r["best"][ell, :, t] * r["total"][ell, :, t]).mean(0),
                    "within_five": len(safe),
                    "restricted_mean": r["best"][safe, :, t].mean(0),
                }
            )
            results[deadline][label] = row
    return results


def diagnostics(j, y, other_j, other_y):
    r = statistics(j, y)
    report = {}
    for key, jj, c in [("time", other_j, other_y), ("angles", j, y[..., ::2, :])]:
        check = statistics(jj, c)
        data = {}
        for field in ("fast", "best", "random"):
            gap = abs(r[field] - check[field])
            data[field] = {"maximum": gap.max((0, 1)), "mean": gap.mean((0, 1))}
        if key == "time":
            data["forecast_max"] = abs(y - c).max((0, 1, 3, 4))
            data["relative_jac_max"] = (
                np.linalg.norm(j - jj, axis=(-2, -1)) / np.linalg.norm(j, axis=(-2, -1))
            ).max(0)
        report[key] = data
    return report


def extended():
    with tempfile.TemporaryDirectory() as wd:
        app = Path(wd) / "extra"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=gnu++17",
                "-fopenmp",
                str(ROOT / "extended.cpp"),
                "-lquadmath",
                "-o",
                str(app),
            ],
            check=True,
        )
        result = np.loadtxt(io.BytesIO(subprocess.check_output([app])))
    rows = result[np.lexsort((result[:, 2], result[:, 1], result[:, 0]))].reshape(4, 2, 4, 5)
    assert np.array_equal(rows[:, 1, 3, 0], [139, 143, 185, 190])
    delta = abs(rows[:, 1, :, 3:] - rows[:, 0, :, 3:]).max((0, 1))
    assert np.max(delta) < 1.0e-5
    return rows[:, 1], delta


def growth_check(r, jobs):
    check = {}
    raw = [rates(k, jobs) for k in (1024, 2048, 4096)]
    # Independently probe the four centre rates sensitive to the last time refinement.
    ext, delta = extended()
    check["quad_deltas"] = delta
    check["quad_outputs"] = ext
    fast = raw[-1][0].copy()
    fast[ext[:, 0, 0].astype(int)] = ext[:, :, 4]
    low, high = ranks(fast[:, -1])
    for a, b, z in raw:
        assert all(
            np.array_equal(np.sort(u, axis=1), np.sort(v, axis=1))
            for u, v in zip(ranks(a[:, -1]), [low, high])
        )
    check["rate_diffs"] = abs(raw[-1][0] - raw[-2][0]).max(0)
    check["sensitive_rate_rows"] = np.flatnonzero(abs(raw[-1][0][:, -1] - raw[-2][0][:, -1]) > 1e-7)
    check["endpoint_disagreements_over_0.1"] = (abs(raw[-1][2] - raw[-2][2]) > 0.1).sum(0)
    check["four_period_value_by_64_period_growth"] = [
        r["best"][u[1:], 2, 2].mean() for u in (low, high)
    ]
    assert np.max(abs(np.exp(fast[:, 0] * 8) - r["sigma"][:, 3]) / (1 + r["sigma"][:, 3])) < 1.0e-5
    return check, fast


def survey(y, jac):
    report = {}
    s = statistics(jac, y)
    band, best, _, responses = layers(y)
    err = abs(reconstruct(responses) - (y - y.mean(-2, keepdims=True)))
    assert err.max() < 1e-10
    assert np.allclose(best[..., 0], s["best"])
    report["inverse_max_error"] = err.max()
    report["layer_winners"] = np.bincount(best.argmax(-1).ravel(), minlength=best.shape[-1])
    report["magnitude_wins"] = int(np.sum(best[..., 1] > best[..., 0]))
    report["certified_by_odd_ceiling"] = int(np.sum(best[..., 1] > band[..., 0]))
    report["best_by_radius_deadline"] = s["best"].mean(0)
    report["max_direction_regret"] = s["regret"].max()
    report["max_linear_gap_tiny"] = abs(s["best"][:, 0] - s["linear"]).max(0)
    s.update(
        magnitude=best[..., 1],
        twice_energy=band[..., 1],
        winner=best.argmax(-1),
        maximum=best.max(-1),
    )
    return s, report


def build(jobs):
    outputs = {}
    print("Primary experiment", flush=True)
    _, jac, bound, y = sitnikov(4096, 512, jobs)
    _, other, _, yc = sitnikov(2048, 512, jobs)
    s, main = survey(y, jac)
    main["determinant_error"] = abs(np.linalg.det(jac) - 1).max(0)
    main["refinement"] = diagnostics(jac, y, other, yc)
    main["contrasts"] = contrasts(s, bound)
    reduced = statistics(jac, y[..., ::2, :])
    main["angles256"] = contrasts(reduced, bound)
    main["max_difference_256_contrast"] = max(
        abs(main["angles256"][k][side]["best"] - main["contrasts"][k][side]["best"]).max()
        for k in STOPS
        for side in ("low", "high")
    )
    assert np.unravel_index(np.argmax(s["magnitude"] - s["best"]), s["best"].shape) == (184, 2, 2)
    main["magnitude_wins_by_eccentricity"] = (
        (s["magnitude"] > s["best"]).reshape(4, 48, 3, 4).sum((1, 2, 3))
    )
    print("Secondary tests", flush=True)
    _, _, _, held = sitnikov(2048, 512, jobs, shift=0.5)
    main["fixed_velocity_magnitude_wins"] = int(
        np.sum(
            binary_gain(held, abs(np.sin((np.arange(512) + 0.5) * np.pi / 256)) > np.sqrt(0.5))
            > statistics(jac, held)["best"]
        )
    )
    sel = selector(y[..., ::8, :], held, jac)
    # Direct check that the simple selector never used the held-out answers for selection.
    alt = selector(y[..., ::8, :], held[..., ::-1, :], jac)
    assert np.array_equal(alt["magnitude"], sel["magnitude"])
    main["selector"] = {
        k: {"average": a.mean(), "by_size": a.mean(0), "example": a[184, 2, 2]}
        for k, a in sel.items()
    }
    main["selector"]["picked_magnitude"] = int(sel["magnitude"].sum())
    main["selector"]["better_worse"] = [
        int(np.sum(q > 1.0e-10)) for q in (sel["joint"] - sel["sign"], sel["sign"] - sel["joint"])
    ]
    print("Extra precision", flush=True)
    main["longer"], rates64 = growth_check(s, jobs)
    print("Equal masses", flush=True)
    _, fj, minimum, fy = figure(1536, 512, jobs)
    _, fj2, _, fy2 = figure(768, 512, jobs)
    f, fig = survey(fy, fj)
    fig.update(minimum_stage_distance=minimum, refinement=diagnostics(fj, fy, fj2, fy2))
    centres, rad = neighbourhood()
    print("Local controls", flush=True)
    runs = []
    for k in (1024, 2048):
        _, _, _, q = sitnikov(k, 512, jobs, centres, rad, 0.5, 4)
        runs.append(local_scores(q[:, :, 2]))
    loc = runs[1]
    local = {}
    for key in ("ring", "disc"):
        local[key] = {col: np.mean(values) for col, values in loc[key].items()}
        local[key]["coarse_wins"] = runs[0][key]["wins"]
        local[key]["max_score_change"] = max(
            np.max(abs(runs[0][key][k] - loc[key][k])) for k in ("sign", "magnitude")
        )
    c = witness()
    report = {
        "main": main,
        "figure": fig,
        "nearby": local,
        "example": describe_witness(c),
        "example512": describe_witness(witness(512)),
    }
    outputs["example.csv"] = [["z", "v"], *c.tolist()]
    outputs["nearby.csv"] = [
        [
            "eccentricity",
            "phase",
            "z",
            "v",
            "ring_sign",
            "ring_magnitude",
            "disc_sign",
            "disc_magnitude",
        ],
        *np.column_stack(
            [centres] + [loc[name][k] for name in ("ring", "disc") for k in ("sign", "magnitude")]
        ).tolist(),
    ]
    outputs["growth.csv"] = [
        ["centre", "rate8", "rate16", "rate32", "rate64"],
        *np.column_stack([np.arange(len(GRID)), rates64]).tolist(),
    ]
    for name, r, stops in [("sitnikov", s, STOPS), ("figure", f, [0.25, 0.5, 1])]:
        fields = [
            "sigma",
            "small",
            "linear",
            "angle",
            "total",
            "best",
            "fast",
            "random",
            "regret",
            "odd",
            "fundamental",
            "magnitude",
            "twice_energy",
            "winner",
            "maximum",
        ]
        rows = [["centre", "radius", "periods"] + fields]
        if name == "sitnikov":
            rows[0] += ["eccentricity", "phase", "z", "v", "peak_height"] + [
                "sample_" + k for k in sel
            ]
        for i, t, h in np.ndindex(r["best"].shape):
            row = [i, R[t], stops[h]] + [
                r[k][i, h] if r[k].ndim == 2 else r[k][i, t, h] for k in fields
            ]
            if name == "sitnikov":
                row += list(GRID[i]) + [bound[i, h]] + [a[i, t, h] for a in sel.values()]
            rows.append(row)
        outputs[name + ".csv"] = rows
    return clean(report), outputs


def check_or_write(save, report, tables):
    OUT.mkdir(exist_ok=True)
    file = OUT / "summary.json"
    if save:
        file.write_text(json.dumps(report, indent=2) + "\n")
    else:

        def compare(a, b):
            if isinstance(a, dict):
                assert a.keys() == b.keys()
                for k in a:
                    compare(a[k], b[k])
            elif isinstance(a, list):
                assert len(a) == len(b)
                for x, y in zip(a, b, strict=True):
                    compare(x, y)
            else:
                np.testing.assert_allclose(a, b, rtol=5.0e-6, atol=2.0e-7)

        compare(report, json.loads(file.read_text()))
    for key, rows in tables.items():
        path = OUT / key
        if save:
            with path.open("w") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(rows[0])
                w.writerows(clean(row) for row in rows[1:])
        else:
            saved = np.loadtxt(path, delimiter=",", skiprows=1)
            np.testing.assert_allclose(saved, np.array(rows[1:]), rtol=5.0e-6, atol=2.0e-7)
    print("Saved" if save else "Verified", len(tables), "tables and numerical summary.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    check_or_write(args.write, *build(args.jobs))
