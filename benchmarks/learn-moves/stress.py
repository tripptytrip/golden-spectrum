"""Consistency veto, fresh complementary starts and a full primary replay."""

import csv
import gzip
import json
import tempfile
from pathlib import Path

import numpy as np

from experiment import (
    BUDGETS,
    DATA,
    SERIES,
    best,
    build,
    evaluate,
    net,
    previous,
    sample,
    setup,
    state,
)
from gate import certified, gate
from model import climb, fit

FRESH = {"check": 3, "ambiguous": 2}
FIELDS = "series seed trials reads start_gap single_pairs group_errors allowed certified proposed_gap actual_gap".split()


def other(series, seed):
    n = 100
    rng = np.random.default_rng([261226970, seed])
    w = rng.permutation(2 * n)
    z = np.empty(2 * n, dtype=int)
    a = 2 * rng.integers(2, size=n) - 1
    z[w[:n]] = a
    z[w[n:]] = -a
    return w, z, 261226971000 + 100 * list(FRESH).index(series) + seed


def assess(name, seed, values, w, z, q):
    models, edges, signs, _ = fit(values)
    accept = gate(values, edges, signs)
    proposal, _ = climb(models["pooled"], z)
    action = proposal if accept else z
    # No truth is passed to the learner. Score all decisions after the gate.
    n = len(w) // 2

    def gap(z):
        return best(n, q) - net(n, q, state(z, w))

    d = int(signs[w[:n]].sum() + (~signs[w[n:]]).sum())
    return [
        name,
        seed,
        int(values[0]),
        int(values[1]),
        gap(z),
        int(edges[w[:n], w[n:]].sum()),
        min(d, 2 * n - d),
        int(accept),
        int(certified(values, edges, signs, w, q)),
        gap(proposal),
        gap(action),
    ]


def run(exe, target=DATA):
    old = previous()
    with (target / "guard.csv").open("w") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(FIELDS)
        for name in [*FRESH, *SERIES]:
            extra = name in FRESH
            if extra:
                n, q, count = 100, FRESH[name], 20
            else:
                n, q, count = SERIES[name]
                stored = json.loads((DATA / (name + ".json")).read_text())["rows"]
                with gzip.open(DATA / (name + ".txt.gz"), "rt") as src:
                    ledger = src.read().splitlines()
                assert len(ledger) == count == len(stored)
            budgets = BUDGETS if n == 100 else BUDGETS[:-1]
            for seed in range(count):
                w, z, r = other(name, seed) if extra else setup(name, seed, old)
                records = sample(exe, w, q, r, budgets)
                if not extra:
                    row = stored[seed]
                    assert row["stream"] == r and row["wiring"] == w.tolist()
                    assert row["start"] == "".join("1" if x > 0 else "0" for x in z)
                    assert row["initial"] == state(z, w) and row["regret"] == best(n, q) - net(
                        n, q, row["initial"]
                    )
                    assert np.array_equal(
                        records[-1], np.fromstring(ledger[seed], dtype=np.int64, sep=" ")
                    )
                for j, v in enumerate(records):
                    if not extra:
                        assert (
                            evaluate(name, seed, w, z, v, j == len(records) - 1) == row["fits"][j]
                        ), (name, seed, j)
                    writer.writerow(assess(name, seed, v, w, z, q))
                out.flush()
            print(name, count, "completed", flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "sample"
        build(exe)
        run(exe)
