"""Paired detection, decision and replacement scores on frozen forecasts."""

import csv
import hashlib
import json
from collections import Counter, defaultdict

import numpy as np

from design import DATA, LAWS, SPLIT, groups
from detector import NAMES
from predict import check_freeze


def alarm(row, method, m):
    if method == "native":
        return row["ref" + str(m)] == "none fits"
    if method == "never":
        return False
    return bool(int(row[f"{method}_{m}"]))


def path(r, method):
    for m in (2, 3):
        if alarm(r, method, m):
            return m, "widen"
        tag = r["ref" + str(m)]
        if tag in LAWS:
            return m, tag
    return 3, "abstain"


def correct(row, name):
    return name in LAWS and LAWS.index(name) == float(row["beta"])


def joined():
    check_freeze()
    path = DATA / "forecasts.csv"
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == (DATA / "forecasts.sha256").read_text().split()[0]
    )
    with path.open() as f, (DATA / "reference.csv").open() as g:
        by_split = defaultdict(list)
        for r, b in zip(csv.DictReader(f), csv.DictReader(g), strict=True):
            assert (r["id"], r["split"]) == (b["id"], b["split"])
            rows = by_split[r["split"]]
            assert len(rows) == int(r["id"])
            rows.append(dict(r, ref2=b["two"], ref3=b["three"]))
    # Only the evaluator opens the fresh measurement at 192.
    for split, rows in by_split.items():
        i = 0
        for k, j, beta, logs in groups(split):
            for value in logs[:, -1, :].mean(1):
                assert int(rows[i]["pair"]) == k and float(rows[i]["beta"]) == beta
                rows[i]["observed"] = float(value)
                i += 1
        assert len(rows) == i
    return by_split


def paired(rows, diff):
    strata = defaultdict(list)
    for row, d in zip(rows, diff, strict=True):
        strata[(row["pair"], row["n"], row["beta"])].append(d)
    rng = np.random.default_rng(231226825)
    boot = np.zeros(10000, dtype=int)
    for group in strata.values():
        z, c = np.unique(group, return_counts=True)
        boot += rng.multinomial(len(group), c / len(group), size=len(boot)) @ z
    return {
        "difference_pp": float(np.mean(diff) * 100),
        "interval_pp": (np.quantile(boot, [0.025, 0.975]) * 100 / len(rows)).tolist(),
        "network_only": diff.count(1),
        "other_only": diff.count(-1),
    }


def performance(rows, method):
    both = [any(alarm(r, method, m) for m in (2, 3)) for r in rows]
    actual = [path(r, method) for r in rows]
    flags = [name == "widen" for _, name in actual]
    bought = [m == 3 for m, _ in actual]
    n = len(rows)
    correct_names = sum(correct(r, name) for r, (_, name) in zip(rows, actual, strict=True))
    wrong = sum(name in LAWS for _, name in actual) - correct_names
    counts = Counter(s for _, s in actual)
    assert sum(flags) + correct_names + wrong + counts["abstain"] == n
    runs = sum((7 + m) * int(r["n"]) for r, (m, _) in zip(rows, actual, strict=True))
    extra = sum(int(r["n"]) for r, fire in zip(rows, flags, strict=True) if fire)
    summary = {
        "either_look": sum(both),
        "first": sum(alarm(r, method, 2) for r in rows),
        "widen": sum(flags),
        "extra_settings": sum(bought),
        "correct_names": correct_names,
        "wrong_names": wrong,
        "abstain": counts["abstain"],
        "runs": runs,
        "confirmation_runs": extra,
    }
    return summary, both, flags


def forecast(rows, method):
    selected = []
    for r in rows:
        m, tag = path(r, method)
        if tag != "widen":
            continue
        old, new, b = [float(r[f"{s}_{m}"]) for s in ("old", "new", "shape")]
        actual = r["observed"]
        selected.append([abs(old - actual), abs(new - actual), abs(b - float(r["beta"])), b])
    if not selected:
        return {"n": 0}
    old, new, err, shape = np.array(selected).T
    return dict(
        n=len(old),
        improved=int((old > new).sum()),
        tied=int((old == new).sum()),
        worsened=int((old < new).sum()),
        old_median=float(np.median(old)),
        new_median=float(np.median(new)),
        old_mean=float(old.mean()),
        new_mean=float(new.mean()),
        exponent_median_error=None if rows[0]["split"] == "bend" else float(np.median(err)),
        within_point_one=None if rows[0]["split"] == "bend" else int((err <= 0.1).sum()),
        at_boundary=int(((shape == -0.5) | (shape == 3)).sum()),
    )


def summary(rows):
    stats = {}
    joint = {}
    flags = {}
    methods = (*NAMES, "native", "never")
    for name in methods:
        stats[name], joint[name], flags[name] = performance(rows, name)
    repairs = {k: forecast(rows, k) for k in methods[:-1]}
    compare = {}
    for name in methods[1:-1]:
        compare[name] = {}
        for view, source in [("either_look", joint), ("path", flags)]:
            diff = [int(x) - int(y) for x, y in zip(source["network"], source[name], strict=True)]
            compare[name][view] = paired(rows, diff)
    conf = {}
    for case in ("inconclusive", "fragile", "none fits", "named"):
        idx = [
            i
            for i, r in enumerate(rows)
            if (r["ref2"] in LAWS if case == "named" else r["ref2"] == case)
        ]
        conf[case] = dict(
            n=len(idx),
            initial=sum(alarm(rows[i], "network", 2) for i in idx),
            adaptive=sum(flags["network"][i] for i in idx),
        )
    by = {}
    for field in ("pair", "n", "beta"):
        by[field] = {}
        for key in sorted({r[field] for r in rows}):
            subset = [r for r in rows if r[field] == key]
            by[field][key] = dict(
                n=len(subset),
                stats={m: performance(subset, m)[0] for m in methods},
                repair=forecast(subset, "network"),
            )
    return dict(
        n=len(rows), stats=stats, repair=repairs, contrasts=compare, first_verdict=conf, breakdown=by
    )


def main():
    data = joined()
    assert tuple(data) == SPLIT[3:]
    report = {s: summary(r) for s, r in data.items()}
    with (DATA / "decisions.csv").open("w") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            [
                "split",
                "id",
                "pair",
                "n",
                "truth",
                "two",
                "three",
                "network",
                "lack",
                "gain",
                "native",
                "network_look",
                "action",
                "old_log",
                "new_log",
                "beta_hat",
                "check_log",
            ]
        )
        for s, rows in data.items():
            for r in rows:
                m, tag = path(r, "network")
                bits = [
                    "".join(str(int(alarm(r, method, look))) for look in (2, 3))
                    for method in (*NAMES, "native")
                ]
                predictions = (
                    [r[k + "_" + str(m)] for k in ("old", "new", "shape")]
                    if tag == "widen"
                    else [""] * 3
                )
                out.writerow(
                    [
                        s,
                        r["id"],
                        r["pair"],
                        r["n"],
                        r["beta"],
                        r["ref2"],
                        r["ref3"],
                        *bits,
                        m,
                        tag,
                        *predictions,
                        r["observed"],
                    ]
                )
    (DATA / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    for k, v in report.items():
        print(k, v["n"], v["stats"]["network"], v["repair"]["network"])


if __name__ == "__main__":
    main()
