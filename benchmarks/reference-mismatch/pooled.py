"""Secondary, nested challenge sets. Take the worst across eligible histories."""

import argparse
import itertools

import numpy as np

from wider import DATA, METHODS, TESTS, clear, decode, m, panel, read_rows, record

BUDGETS = ("shared", "half", "edge", "beyond", *METHODS)


def scenarios():
    yield "base", 1
    for t in TESTS:
        yield t, 1
        yield t, -1


def make(p, code):
    test, flip = list(scenarios())[code]
    if test == "base":
        return np.zeros((2, 4 * p["periods"]))
    return flip * np.array(decode(p, test))


def assess(cfg, plans, scores, jobs):
    out = [dict(key, policy=p["policy"]) for key, p in zip(m.keys(cfg), plans, strict=True)]
    valid = [j for j, p in enumerate(plans) if p["policy"] == 1]
    for code, (test, flip) in enumerate(scenarios()):
        err = np.zeros((2, len(out), 32))
        for j in valid:
            p = plans[j]
            err[:, j, : 4 * p["periods"]] = make(p, code)
        z = m.histories(cfg, err[0], 2048, jobs)
        x = z if test in ("base", "shared") else m.histories(cfg, err[1], 2048, jobs)
        for j in valid:
            p = plans[j]
            mins = {kind: min(clear(p, kind, z[j], x[j])) for kind in METHODS}
            if test != "base" and flip == 1:
                kind = test if test in METHODS else "fixed"
                assert abs(mins[kind] - scores[j][test + "_margin"]) < 1e-8
            for name in BUDGETS:
                if test != "base" and p[test + "_ppm"] > p[name + "_ppm"]:
                    continue
                margin = mins[name if name in METHODS else "fixed"]
                if margin < out[j].get(name + "_margin", np.inf) - 1.0e-11:
                    out[j][name + "_margin"] = margin
                    out[j][name + "_code"] = code
        print(code, test, flip, flush=True)
    for j in valid:
        row = out[j]
        values = [row[t + "_margin"] for t in BUDGETS[:4]]
        assert all(b <= a + 2e-11 for a, b in itertools.pairwise(values))
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--jobs", type=int, default=14)
    args = cli.parse_args()
    if not __debug__ or args.jobs < 1:
        cli.error("Enable assertions and use a positive job count.")
    for tag in ("standard", "wide"):
        plans, scores = (read_rows(DATA / f"{tag}-{x}.csv") for x in ["plans", "scores"])
        rows = assess(panel(tag), plans, scores, args.jobs)
        record(DATA / f"{tag}-pooled.csv", rows, args.write)
