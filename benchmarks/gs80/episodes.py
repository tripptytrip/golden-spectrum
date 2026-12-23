"""Build potential outcomes for an offline experiment. No policy sees future readings."""

import argparse
import gzip
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np
from kepler import rank
from research_loop import selfcheck as sc
from research_loop.analysis import (
    choose_space,
    decide,
    fit_laws,
    fragility,
    prediction_body,
)
from research_loop.planner import plan_heldout

from settings import DATA, specs, stream


def constants(truth, a, h):
    # Each law starts at a at size 8 and ends at a*exp(h) at size 32.
    if truth == "linear":
        b = a * math.expm1(h) / 24
        return {"a": b, "b": a - 8 * b}
    if truth == "logarithmic":
        b = a * math.expm1(h) / math.log(4)
        return {"a": b, "b": a - math.log(8) * b}
    f = {"power": math.log, "exponential": float, "exponential_area": lambda x: x * x}[truth]
    b = h / (f(32) - f(8))
    return {"a": a * math.exp(-b * f(8)), "b": b}


def draw(split, i, spec):
    pair, truth, n, spread, rep = spec
    rng = np.random.default_rng(stream(split, i))
    a = math.exp(rng.uniform(math.log(10), math.log(100)))
    h = math.exp(rng.uniform(math.log(0.15), math.log(1.45)))
    native = split == "native"
    params = sc.TRUE_LAWS[truth] if native else constants(truth, a, h)
    question = replace(
        sc.synthetic_question("pair", n),
        laws=pair,
        max_rounds=1,
        scatter="varying" if native else "pooled",
    )
    exp = sc.SyntheticExperimenter(truth, params, question, spread, rng)
    if not native:
        assert np.allclose([exp.truth(8), exp.truth(32)], [a, a * math.exp(h)])
    fit = exp.measure(question.fit_at, 0).observations
    # Use a fixed draw per setting independent of which arms buy it.
    samples = exp.measure(question.heldout_pool, 0).observations
    return question, fit, {o.label: o for o in samples}


def prepare(q, fit):
    space = choose_space(q, fit)
    fits = fit_laws(q, q.laws, fit, space)
    ranking = rank(fits)
    if ranking.best is None:
        return None
    plan = plan_heldout(q, ranking, fit, q.heldout_pool, space, q.max_runs - q.cost(q.fit_at))
    order = [e["label"] for e in sorted(plan["candidates"], key=lambda e: (-e["score"], -e["x"]))]
    assert sorted(order[:3]) == plan["chosen"] and len(order) == 5
    preds = {
        e.name: prediction_body(e.fit, q.heldout_pool, fit, space)
        for e in ranking.entries
        if e.eligible
    }
    return space, plan, order, preds


def observe_now(q, fit, prepared, two):
    space, plan, order, preds = prepared
    assert set(two) == set(order[:2])
    # Nothing about the other three measured values, unobserved truth,
    # generator labels, seeds, individual test decisions or joint results.
    desc = []
    for p in sorted(preds.values(), key=lambda p: (p["bic"], p["law"])):
        at = [p["labels"].index(x) for x in order]
        cov = np.asarray(p["cov"])[np.ix_(at, at)].copy()
        noise = p["noise_variance"]
        if noise is None:
            # The varying-scatter stress test may provide only predicted bands.
            lower = np.log(np.maximum(np.asarray(p["low"])[at], 1e-100))
            upper = np.log(np.maximum(np.asarray(p["high"])[at], 1e-100))
            diag = np.maximum(((upper - lower) / 3.92) ** 2 - np.diag(cov), 1e-12)
        else:
            diag = noise / q.repeats
        cov += np.eye(len(at)) * diag
        desc.append(
            dict(
                bic=p["bic"], mu=np.asarray(p["centre"])[at].tolist(), cov=cov.tolist(), noise=noise
            )
        )
    visible = dict(
        order=order,
        n=q.repeats,
        model=desc,
        y=[two[x].centre(space) for x in order[:2]],
        se=[two[x].scatter(space) / math.sqrt(q.repeats) for x in order[:2]],
    )
    return visible


def finish(q, fit, prep, samples, arm, robust=False):
    space, plan, order, preds = prep
    keys = order[:2] + ([order[1 + arm]] if arm else [])
    held = [samples[x] for x in sorted(keys)]
    decision = decide(q, fit, held, preds, space)
    tag = decision["verdict"]
    if robust and tag == "found":
        checks = fragility(q, fit, held, decision, space)
        if any(not v["agrees"] for v in checks):
            tag = "fragile"
    return decision["law"] if tag == "found" else tag


def generate(args):
    split, i, spec = args
    q, fit, samples = draw(split, i, spec)
    pair, truth, n, spread, rep = spec
    result = dict(i=i, truth=truth, pair=pair, n=n)
    prep = prepare(q, fit)
    if prep is None:
        return dict(result, view=None, answers=["none fits"] * 4)
    order = prep[2]
    view = observe_now(q, fit, prep, {x: samples[x] for x in order[:2]})
    answers = [finish(q, fit, prep, samples, arm) for arm in range(4)]
    return dict(result, view=view, answers=answers)


def build(split, jobs):
    start = time.monotonic()
    cases = [(split, i, s) for i, s in enumerate(specs(split))]
    dest = DATA / (split + ".jsonl.gz")
    tmp = dest.with_suffix(".partial")
    with gzip.open(tmp, "wt", compresslevel=4) as f, ProcessPoolExecutor(max_workers=jobs) as pool:
        for j, out in enumerate(pool.map(generate, cases, chunksize=10), 1):
            print(json.dumps(out, separators=(",", ":"), allow_nan=False), file=f)
            if j % 1000 == 0 or j == len(cases):
                print(split, j, round(time.monotonic() - start, 1), flush=True)
    tmp.replace(dest)


if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    arg.add_argument("splits", nargs="+")
    arg.add_argument("--jobs", type=int, default=6)
    args = arg.parse_args()
    for split in args.splits:
        build(split, args.jobs)
