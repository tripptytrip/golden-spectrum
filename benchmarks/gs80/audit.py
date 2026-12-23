"""Recreate an experiment with a metered observation interface. Audit native verdicts."""

import argparse
import gzip
import json
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import lru_cache

from research_loop.experiment import Measurement
from research_loop.ledger import Ledger
from research_loop.loop import ask

from episodes import decide, draw, fragility, observe_now, prepare
from network import Policy
from settings import DATA, specs


class Meter:
    """The selector never sees the reservoir. A charge is for one full setting."""

    def __init__(self, observations):
        self._obs = observations
        self.used = []

    def take(self, label):
        if label in self.used:
            raise ValueError("duplicate purchase")
        self.used.append(label)
        return self._obs[label]

    def offset(self):
        return 0

    def measure(self, labels, since):
        reads = [self.take(x) for x in sorted(labels)]
        return Measurement(reads, runs=sum(r.n for r in reads))


def result(d):
    return d["law"] if d["verdict"] == "found" else d["verdict"]


def full(q, fit, obs, keys, baseline):
    src = Meter({**{o.label: o for o in fit}, **obs})
    if not baseline:
        q = replace(q, heldout_per_round=len(keys), heldout_pool=tuple(sorted(keys)))
    ledger = Ledger(None)
    outcome = ask(q, src, ledger)
    assert ledger.verify() == []
    assert sorted(src.used) == sorted([*q.fit_at, *keys])
    assert outcome.runs == (len(q.fit_at) + len(keys)) * q.repeats
    return outcome.law or outcome.verdict


@lru_cache(None)
def get_policy():
    return Policy(DATA / "weights.json")


def check(args):
    split, spec, row = args
    i = row["i"]
    q, fit, obs = draw(split, i, spec)
    prep = prepare(q, fit)
    assert prep is not None
    space, plan, order, preds = prep
    meter = Meter(obs)
    now = {x: meter.take(x) for x in order[:2]}
    v = observe_now(q, fit, prep, now)
    assert v == row["view"]
    a = get_policy()(v)
    assert len(meter.used) == 2 and a in (0, 1, 2, 3)
    if a:
        x = order[a + 1]
        now[x] = meter.take(x)
    assert len(meter.used) == 2 + bool(a)
    # Confirm the actual label using only purchased values.
    d0 = decide(q, fit, [now[x] for x in sorted(now)], preds, space)
    assert result(d0) == row["answers"][a]

    def terminal(keys, check):
        readings = [obs[x] for x in sorted(keys)]
        d = decide(q, fit, readings, preds, space)
        if (
            check
            and d["verdict"] == "found"
            and any(not v["agrees"] for v in fragility(q, fit, readings, d, space))
        ):
            return "fragile"
        return result(d)

    singles = [terminal([x], False) for x in order[:2]]
    fixed = terminal([64, 128], False)
    armsets = {0: order[:2], 1: order[:3], a: list(now)}
    guarded = {j: terminal(keys, True) for j, keys in armsets.items()}
    matches = split == "native" or i % 40 == 0
    if matches:
        for j, is_plan in [(1, True), (a, False)]:
            actual = full(q, fit, obs, armsets[j], is_plan)
            assert guarded[j] == actual, (i, j, guarded[j], actual)
    return dict(
        i=i,
        action=a,
        singles=singles,
        fixed=fixed,
        planner=guarded[1],
        network=guarded[a],
        current=guarded[0],
        full_check=matches,
    )


def run(split, jobs):
    start = time.monotonic()
    with gzip.open(DATA / (split + ".jsonl.gz")) as f:
        rows = [json.loads(s) for s in f]
    tasks = [(split, s, r) for s, r in zip(specs(split), rows, strict=True)]
    path = DATA / (split + "-audit.jsonl.gz")
    with (
        gzip.open(path.with_suffix(".partial"), "wt") as f,
        ProcessPoolExecutor(max_workers=jobs) as pool,
    ):
        for count, out in enumerate(pool.map(check, tasks, chunksize=6), 1):
            print(json.dumps(out, separators=(",", ":")), file=f)
            if count % 300 == 0 or count == len(tasks):
                print(split, count, round(time.monotonic() - start, 1), flush=True)
    path.with_suffix(".partial").replace(path)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("splits", nargs="+")
    p.add_argument("--jobs", type=int, default=8)
    args = p.parse_args()
    for split in args.splits:
        run(split, args.jobs)
