"""Paired comparisons. Scoring labels are opened only after neural decisions."""

import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict

import numpy as np

from network import Policy, scores, select
from settings import DATA, ROOT, specs


def check_freeze():
    for line in (ROOT / "frozen.sha256").read_text().splitlines():
        sha, path = line.split()
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == sha, path


def load(name):
    with gzip.open(DATA / (name + ".jsonl.gz")) as f:
        rows = [json.loads(line) for line in f]
    assert all(i == r["i"] for i, r in enumerate(rows))
    return rows


def choices(rows):
    views = [r["view"] for r in rows]
    assert all(views)
    n = len(views)
    actions = {"planner": np.ones(n, dtype=int), "combine": np.zeros(n, dtype=int)}
    priorities = {}
    for name in ("readings", "bits", "blind"):
        m = Policy(DATA / "weights.json", name)
        gains = [scores(v, name, m.weights) for v in views]
        actions[name] = np.asarray([select(g, m.threshold) for g in gains])
        priorities[name] = np.array([np.max(g) if g is not None else float("inf") for g in gains])
        if name == "readings":
            assert np.array_equal(actions[name], np.array([m(v) for v in views]))
    actions["stop_only"] = (actions["readings"] > 0).astype(int)
    # These two non-neural controls use the actual result of combining the two now.
    actions["gate"] = np.array([int(r["answers"][0] not in r["pair"]) for r in rows])
    actions["gate_open"] = np.array([int(r["answers"][0] == "inconclusive") for r in rows])
    return actions, priorities


def match(rows, actions, priorities):
    nrep = np.array([r["n"] for r in rows])
    count = len(rows)
    rng = np.random.default_rng(8102301)
    score = {"random": rng.random(count), "gate": actions["gate_open"] + rng.random(count)}
    score.update({s: priorities[s] for s in ("bits", "blind")})
    for key, rank in score.items():
        bought = np.zeros(count, dtype=int)
        for rep in np.unique(nrep):
            loc = np.flatnonzero(nrep == rep)
            k = (actions["readings"][loc] > 0).sum()
            ix = loc[np.argsort(-rank[loc], kind="stable")[:k]]
            # For ablations, choose the best-scoring remaining setting even if all
            # gains were below their original validation cutoffs.
            if key in ("blind", "bits"):
                p = Policy(DATA / "weights.json", key)
                bought[ix] = [1 + int(scores(rows[i]["view"], key, p.weights).argmax()) for i in ix]
            else:
                bought[ix] = 1
        assert sum(nrep[bought > 0]) == sum(nrep[actions["readings"] > 0])
        actions["matched_" + key] = bought


def flag(row, value):
    return int(value == row["truth"]), int(value in row["pair"] and value != row["truth"])


def evaluation(rows, acts, answers):
    n = len(rows)
    rep = np.array([r["n"] for r in rows])
    flags = np.array([flag(r, k) for r, k in zip(rows, answers, strict=True)])
    right, wrong = flags.sum(axis=0).tolist()
    costs = rep * (acts > 0)
    fixed = int(rep.sum())
    extra = int(costs.sum())
    info = {
        "correct": right,
        "wrong": wrong,
        "abstained": n - right - wrong,
        "none_fit": answers.count("none fits"),
        "fragile": answers.count("fragile"),
        "stopped": int(sum(acts == 0)),
        "bought": int(sum(acts > 0)),
        "extra_runs": extra,
        "heldout_runs": 2 * fixed + extra,
        "total_runs": 9 * fixed + extra,
        "arms": dict(Counter(map(int, acts))),
    }
    return info, np.c_[flags, costs]


def paired(rows, A, B):
    # Sampling counts of unique vectors is equivalent to resampling entire paired rows.
    strata = defaultdict(list)
    dif = A - B
    dif[:, 2] *= -1
    for x, r in zip(dif, rows, strict=True):
        strata[(*r["pair"], r["truth"], r["n"])].append(x)
    rng = np.random.default_rng(812345)
    sim = np.zeros((10000, 3), dtype=np.int64)
    for group in strata.values():
        d, c = np.unique(group, axis=0, return_counts=True)
        sim += rng.multinomial(len(group), c / len(group), size=10000) @ d
    totals = sum(r["n"] for r in rows)

    def ci(i, denominator):
        point = dif[:, i].sum()
        lb, ub = np.quantile(sim[:, i], [0.025, 0.975])
        return [point * 100 / denominator, lb * 100 / denominator, ub * 100 / denominator]

    return dict(
        correct_pp=ci(0, len(rows)),
        wrong_pp=ci(1, len(rows)),
        saved_total_pct=ci(2, 10 * totals),
        saved_heldout_pct=ci(2, 3 * totals),
        gained=int((dif[:, 0] > 0).sum()),
        lost=int((dif[:, 0] < 0).sum()),
        wrong_added=int((dif[:, 1] > 0).sum()),
        wrong_prevented=int((dif[:, 1] < 0).sum()),
    )


def evaluate(split, include_audit=True):
    rows = load(split)
    for row, (pair, truth, n, noise, rep) in zip(rows, specs(split), strict=True):
        assert pair == tuple(row["pair"]) and n == row["n"] and truth == row["truth"]
    actions, priorities = choices(rows)
    if split == "test":
        match(rows, actions, priorities)
    names = {k: [r["answers"][j] for r, j in zip(rows, a, strict=True)] for k, a in actions.items()}
    net = actions["readings"]
    result = dict(n=len(rows), fallbacks=sum(len(r["view"]["model"]) != 2 for r in rows))
    audited = include_audit and split in ("test", "native")
    if audited:
        checks = load(split + "-audit")
        assert len(checks) == len(rows)
        assert np.array_equal([c["action"] for c in checks], net)
        result["full_ask_runs"] = 2 * sum(c["full_check"] for c in checks)
        names["fixed_128_64"] = [c["fixed"] for c in checks]
        actions["fixed_128_64"] = np.zeros(len(rows), dtype=int)
        for k, tag in [("planner", "planner"), ("readings", "network"), ("combine", "current")]:
            actions["veto_" + k] = actions[k]
            names["veto_" + k] = [c[tag] for c in checks]
        gate = [int(c["current"] not in r["pair"]) for r, c in zip(rows, checks)]
        actions["veto_gate"] = np.array(gate)
        names["veto_gate"] = [c["planner"] if j else c["current"] for c, j in zip(checks, gate)]
        only_joint = [
            i
            for i, (r, c) in enumerate(zip(rows, checks))
            if all(s not in r["pair"] for s in c["singles"]) and r["answers"][0] == r["truth"]
        ]
        result["joint_only"] = {
            "n": len(only_joint),
            "stopped": int((net[only_joint] == 0).sum()),
            "examples": [i for i in only_joint if net[i] == 0][:8],
        }
    perf = {}
    data = {}
    for k, acts in actions.items():
        perf[k], data[k] = evaluation(rows, acts, names[k])
    result["scores"] = perf
    result["differences"] = {}
    for k in data:
        if k == "readings":
            continue
        model = "veto_readings" if k.startswith("veto_") else "readings"
        if k == model:
            continue
        result["differences"][k] = paired(rows, data[model], data[k])
    result["by_noise"] = {}
    for cost in (4, 20):
        ix = [i for i, r in enumerate(rows) if r["n"] == cost]
        result["by_noise"][cost] = {
            k: evaluation([rows[i] for i in ix], actions[k][ix], [names[k][i] for i in ix])[0]
            for k in ("planner", "readings", "gate", "combine")
        }
    compare = result["differences"]["planner"]
    result["passes_primary_margins"] = (
        bool(
            compare["correct_pp"][1] >= -1
            and compare["wrong_pp"][2] <= 0.5
            and compare["saved_total_pct"][1] > 0
        )
        if split == "test"
        else None
    )
    after = [i for i in range(len(rows)) if net[i] > 0]
    stop = [i for i in range(len(rows)) if net[i] == 0]

    def pair_summary(ix):
        return dict(
            n=len(ix),
            would_gain_from_planner=int(
                sum(data["planner"][i, 0] > data["combine"][i, 0] for i in ix)
            ),
            would_lose_from_planner=int(
                sum(data["planner"][i, 0] < data["combine"][i, 0] for i in ix)
            ),
            correct_combining=int(sum(data["combine"][i, 0] for i in ix)),
            correct_network=int(sum(data["readings"][i, 0] for i in ix)),
            wrong_network=int(sum(data["readings"][i, 1] for i in ix)),
        )

    result["action_breakdown"] = dict(buy=pair_summary(after), finish=pair_summary(stop))
    result["selected_settings"] = dict(
        Counter(str(r["view"]["order"][j + 1]) for r, j in zip(rows, net) if j)
    )
    if audited:
        with (DATA / (split + "-decisions.csv")).open("w") as f:
            out = csv.writer(f)
            out.writerow(
                [
                    "id",
                    "candidate_a",
                    "candidate_b",
                    "truth",
                    "runs_per_setting",
                    "old_1",
                    "old_2",
                    "planner_next",
                    "selected",
                    "score_per_run",
                    "single_1",
                    "single_2",
                    *names,
                ]
            )
            for i, (r, j) in enumerate(zip(rows, net, strict=True)):
                order = r["view"]["order"]
                out.writerow(
                    [
                        i,
                        *r["pair"],
                        r["truth"],
                        r["n"],
                        *order[:3],
                        order[j + 1] if j else "combine",
                        round(priorities["readings"][i], 9),
                        *checks[i]["singles"],
                        *[v[i] for v in names.values()],
                    ]
                )
    return result


if __name__ == "__main__":
    check_freeze()
    results = {}
    for name in ("test", "transfer", "missing", "native"):
        r = evaluate(name)
        results[name] = r
        print(name, r["scores"]["readings"], r["differences"]["planner"], flush=True)
    (DATA / "summary.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
