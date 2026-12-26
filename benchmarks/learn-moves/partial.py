"""A fallback for when only the strongest relationships appear usable."""

import csv
import tempfile
from fractions import Fraction as F
from pathlib import Path

import numpy as np

from experiment import BUDGETS, DATA, best, build, net, sample, state
from gate import certified, gate
from model import climb, fit


def partial_gate(values, edges):
    if not (edges.sum(1) == 1).all():
        return False
    k = len(edges)
    sel = edges[np.triu_indices(k, 1)]
    raw = values[2 + k :]
    t = int(values[0])
    a = 2 * (F(int(values[2 : 2 + k].sum()), t * k) - F(1, 3 * k))
    tau = F(int(raw[sel].sum()), 2 * t * int(sel.sum()))
    b = F(int(raw[~sel].sum()), 2 * t * int((~sel).sum()))
    return b >= 0 and 2 * (tau - b) > abs(a) + 2 * b


def apply(values, z):
    models, edges, groups, _ = fit(values)
    full, _ = climb(models["pooled"], z)
    trusted = gate(values, edges, groups)
    veto = full if trusted else z
    mode = "full" if trusted else "hold"
    out = veto
    if not trusted and partial_gate(values, edges):
        mode = "sparse"
        out, _ = climb(models["sparse"], z)
    return mode, edges, groups, full, veto, out


def run(exe, target=DATA):
    n = 100
    with (target / "partial.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            "seed q trials reads mode correct errors certificate start_gap full_gap veto_gap final_gap a b repeated omitted".split()
        )
        for seed in range(20):
            rng = np.random.default_rng([261226980, seed])
            w = rng.permutation(2 * n)
            z = 2 * rng.integers(2, size=2 * n) - 1
            for q in (1, 2, 3):
                for v in sample(exe, w, q, 261226981000 + seed, BUDGETS):
                    mode, edges, g, full, veto, out = apply(v, z)
                    # Evaluator only.
                    correct = int(edges[w[:n], w[n:]].sum())
                    d = int(g[w[:n]].sum() + (~g[w[n:]]).sum())
                    outcomes = [state(x, w) for x in (z, full, veto, out)]
                    gaps = [best(n, q) - net(n, q, s) for s in outcomes]
                    cert = (
                        certified(v, edges, g, w, q)
                        if mode == "full"
                        else (mode == "sparse" and correct == n)
                    )
                    writer.writerow(
                        [
                            seed,
                            q,
                            int(v[0]),
                            int(v[1]),
                            mode,
                            correct,
                            min(d, 2 * n - d),
                            int(cert),
                            *gaps,
                            *outcomes[-1],
                        ]
                    )
            f.flush()
            print("Completed fresh layout", seed, flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "sample"
        build(exe)
        run(exe)
