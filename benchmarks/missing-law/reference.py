"""Obtain both Research Loop verdicts without access to size 192."""

import argparse
import csv
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np
from kepler import rank
from research_loop.analysis import decide, fit_laws, fragility, prediction_body
from research_loop.experiment import Measurement, observe
from research_loop.ledger import Ledger
from research_loop.loop import ask
from research_loop.selfcheck import synthetic_question

from design import DATA, LAWS, NOISE, PAIRS, SIZES, SPLIT, groups

TESTS = SPLIT[3:]


class Stored:
    def __init__(self, entries):
        self.values = {r.label: r for r in entries}
        self.used = []

    def offset(self):
        return 0

    def measure(self, labels, since):
        assert all(x in self.values and x not in self.used for x in labels)
        self.used.extend(labels)
        obs = [self.values[x] for x in sorted(labels)]
        return Measurement(obs, runs=sum(r.n for r in obs))


def terminal(q, fit, held, preds):
    d = decide(q, fit, held, preds, "log")
    if d["verdict"] != "found":
        return d["verdict"]
    if any(not v["agrees"] for v in fragility(q, fit, held, d, "log")):
        return "fragile"
    return d["law"]


def judge(t):
    split, i, k, n, logs = t
    assert logs.shape == (10, n)
    pair = tuple(LAWS[v] for v in PAIRS[k])
    obs = [
        observe(x, [dict(x=x, seed=b + 1, y=float(np.exp(z))) for b, z in enumerate(s)])
        for x, s in zip(SIZES[:10].astype(int).tolist(), logs, strict=True)
    ]
    fit = obs[:7]
    q = replace(synthetic_question("omission", n), laws=pair, scatter="pooled", max_rounds=1)
    fits = fit_laws(q, pair, fit, "log")
    ranking = rank(fits)
    results = []
    for at in (9, 10):
        held = sorted(obs[7:at], key=lambda o: o.label)
        labels = tuple(o.label for o in held)
        config = replace(q, heldout_pool=labels, heldout_per_round=len(labels))
        preds = {
            e.name: prediction_body(e.fit, labels, fit, "log") for e in ranking.entries if e.eligible
        }
        tag = terminal(config, fit, held, preds) if ranking.best else "none fits"
        if i % 100 == 0:
            ledger = Ledger(None)
            source = Stored(obs[:at])
            full = ask(config, source, ledger)
            assert not ledger.verify()
            assert (full.law or full.verdict) == tag, (split, i, at, tag, full)
            assert full.runs == n * at and len(source.used) == at
        results.append(tag)
    return split, i, *results


def cases():
    for split in TESTS:
        i = 0
        for k, j, beta, logs in groups(split):
            for log in logs:
                yield split, i, k, NOISE[j][0], log[:10]
                i += 1


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--jobs", type=int, default=8)
    args = p.parse_args()
    t = time.monotonic()
    dest = DATA / "reference.csv"
    with (
        dest.with_suffix(".partial").open("w") as out,
        ProcessPoolExecutor(max_workers=args.jobs) as pool,
    ):
        f = csv.writer(out, lineterminator="\n")
        f.writerow(["split", "id", "two", "three"])
        for count, row in enumerate(pool.map(judge, cases(), chunksize=10), 1):
            if count % 500 == 0 or row[1] == 0:
                print(row[0], count, round(time.monotonic() - t, 1), flush=True)
                out.flush()
            f.writerow(row)
    dest.with_suffix(".partial").replace(dest)
