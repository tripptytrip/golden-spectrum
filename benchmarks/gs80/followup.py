"""Fresh stream for the combine-first comparison. No retraining."""

import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from audit import Meter, get_policy, result
from episodes import decide, draw, fragility, observe_now, prepare
from score import check_freeze, evaluation, paired
from settings import DATA, specs


def trial(task):
    i, spec = task
    q, fit, obs = draw("test", 100000 + i, spec)
    prep = prepare(q, fit)
    space, plan, order, preds = prep
    cache = {}

    def conclude(values):
        labels = tuple(sorted(values))
        if labels in cache:
            return cache[labels]
        held = [values[k] for k in labels]
        d = decide(q, fit, held, preds, space)
        tag = result(d)
        if d["verdict"] == "found" and any(
            not v["agrees"] for v in fragility(q, fit, held, d, space)
        ):
            tag = "fragile"
        cache[labels] = tag
        return tag

    def follow(strategy):
        account = Meter(obs)
        first = [128, 64] if strategy.startswith("fixed") else order[:2]
        values = {x: account.take(x) for x in first}
        extra = None
        if strategy == "planner":
            extra = order[2]
        elif strategy == "network" or (strategy == "hybrid" and conclude(values) not in q.laws):
            selected = get_policy()(observe_now(q, fit, prep, values))
            if selected:
                extra = order[1 + selected]
        elif strategy in ("gate", "fixed_gate") and conclude(values) not in q.laws:
            extra = order[2] if strategy == "gate" else 96
        if extra is not None:
            values[extra] = account.take(extra)
        assert len(account.used) == 2 + (extra is not None)
        return [extra, conclude(values)]

    runs = {s: follow(s) for s in ("planner", "network", "gate", "hybrid", "fixed", "fixed_gate")}
    return {
        "i": i,
        "pair": q.laws,
        "n": q.repeats,
        "truth": spec[1],
        "first": order[:2],
        "runs": runs,
    }


def summarize(rows):
    estimates = {}
    records = {}
    for k in rows[0]["runs"]:
        buys = np.array([int(r["runs"][k][0] is not None) for r in rows])
        names = [r["runs"][k][1] for r in rows]
        info, records[k] = evaluation(rows, buys, names)
        del info["arms"]
        estimates[k] = info
    deltas = {k: paired(rows, records["hybrid"], v) for k, v in records.items() if k != "hybrid"}
    return {"scores": estimates, "hybrid_differences": deltas}


if __name__ == "__main__":
    check_freeze()
    p = argparse.ArgumentParser()
    p.add_argument("--jobs", type=int, default=8)
    args = p.parse_args()
    start = time.monotonic()
    rows = []
    dest = DATA / "followup.jsonl"
    with (
        dest.with_suffix(".partial").open("w") as out,
        ProcessPoolExecutor(max_workers=args.jobs) as pool,
    ):
        for r in pool.map(trial, enumerate(specs("test")), chunksize=8):
            rows.append(r)
            print(json.dumps(r, separators=(",", ":")), file=out)
            if len(rows) % 400 == 0:
                print(len(rows), round(time.monotonic() - start, 1), flush=True)
    assert len(rows) == 4800
    dest.with_suffix(".partial").replace(dest)
    stats = summarize(rows)
    (DATA / "followup-summary.json").write_text(json.dumps(stats, indent=2) + "\n")
    for k, d in stats["scores"].items():
        print(k, d)
