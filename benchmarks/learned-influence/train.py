"""Rebuild the action-value fits without importing any evaluation code."""

import json
from concurrent.futures import ProcessPoolExecutor

from game import ROOT
from learn import fit_gate


def jobs():
    for kind in ("gate", "raw", "mask", "shuffle"):
        for mode in ("one", "two"):
            for seed in range(201, 206 if kind in ("raw", "gate") else 203):
                yield kind, mode, seed


def run(spec):
    kind, mode, seed = spec
    params, w, trace = fit_gate(seed, mode, ablation=kind, raw=kind == "raw")
    return dict(
        kind=kind,
        mode=mode,
        seed=seed,
        params=[a.tolist() for a in params],
        forecaster=w.tolist(),
        trace=trace,
    )


def suite(workers=8):
    with ProcessPoolExecutor(workers) as pool:
        results = []
        for r in pool.map(run, jobs()):
            results.append(r)
            print(
                r["seed"],
                r["mode"],
                r["kind"],
                r["params"][0] if r["kind"] != "raw" else "",
                flush=True,
            )
        return results


if __name__ == "__main__":
    (ROOT / "data" / "fits.json").write_text(json.dumps(suite(), indent=1) + "\n")
