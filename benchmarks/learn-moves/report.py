"""Aggregate the archived live and replay controls without model fitting."""

import csv
import json
from collections import Counter, defaultdict

from experiment import DATA, SERIES


def fitted(name):
    g = json.loads((DATA / (name + ".json")).read_text())
    rows = g["rows"]
    summary = dict(
        n=g["n"],
        q=g["quarters"],
        total=len(rows),
        start_optimal=sum(r["regret"] == 0 for r in rows),
        start_gap=sum(r["regret"] for r in rows),
        snapshots=[],
    )
    for ts in zip(*(r["fits"] for r in rows), strict=True):
        table = {}
        for method in ts[0]["scores"]:
            cases = [t["scores"][method] for t in ts]
            table[method] = dict(
                optimal=sum(c["regret"] == 0 for c in cases),
                coverage=sum(c["last"][2:] == [0, 0] for c in cases),
                end_gap=sum(c["regret"] for c in cases),
                deteriorated=sum(
                    c["regret"] > r["regret"] for c, r in zip(cases, rows, strict=True)
                ),
                **{
                    k: sum(c[k] for c in cases)
                    for k in ("singles", "pairs", "partners", "better", "tied", "worse")
                },
            )
        summary["snapshots"].append(
            dict(
                trials=ts[0]["budget"],
                reads=sum(t["reads"] for t in ts),
                edges=sum(t["correct"] == g["n"] for t in ts),
                split=sum(t["errors"] == 0 for t in ts),
                errors=sum(t["errors"] for t in ts),
                methods=table,
            )
        )
    return summary


def group(name):
    groups = defaultdict(list)
    with (DATA / (name + ".csv")).open() as src:
        for row in csv.DictReader(src):
            key = row.get("series", row.get("q")) + "_" + row["trials"]
            groups[key].append(
                {k: (v if k in ("mode", "series") else int(v)) for k, v in row.items()}
            )
    return groups


def summarize():
    final = {s: fitted(s) for s in SERIES}
    guard = {}
    for k, v in group("guard").items():
        guard[k] = dict(
            total=len(v),
            initial=sum(r["start_gap"] == 0 for r in v),
            accept=sum(r["allowed"] for r in v),
            certified=sum(r["certified"] for r in v),
            base_optimal=sum(r["proposed_gap"] == 0 for r in v),
            final_optimal=sum(r["actual_gap"] == 0 for r in v),
            base_worse=sum(r["proposed_gap"] > r["start_gap"] for r in v),
            final_worse=sum(r["actual_gap"] > r["start_gap"] for r in v),
        )
    partial = {}
    for k, v in group("partial").items():
        partial[k] = dict(
            total=len(v),
            modes=dict(Counter(r["mode"] for r in v)),
            correct=sum(r["correct"] == 100 for r in v),
            certificate=sum(r["certificate"] for r in v),
            full=sum(r["full_gap"] == 0 for r in v),
            veto=sum(r["veto_gap"] == 0 for r in v),
            complete=sum(r["repeated"] == r["omitted"] == 0 for r in v),
            optimal=sum(r["final_gap"] == 0 for r in v),
            worse=sum(r["final_gap"] > r["start_gap"] for r in v),
        )
    return dict(main=final, guard=guard, partial=partial)


if __name__ == "__main__":
    s = summarize()
    (DATA / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    for k, o in s["partial"].items():
        print(k, o)
