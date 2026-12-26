"""Try the preceding frozen predictor on every smaller integer. No factor in the search."""

import csv
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "learned-measurement"
sys.path.insert(0, str(OLD))
from choose import MENUS, check, line_fit, model
from net import coordinates


def tasks():
    for name in ("interior", "larger", "gap"):
        t, x = MENUS[name]
        for target in t:
            yield name, int(target), int(x[0]), int(x[-1])
    for d in range(1, 7):
        for x in range(33, 64, 2):
            yield f"depth{d}", x * 2**d, 33, 64


def experiment():
    check()
    check("data/choices.sha256")
    weights, primary = model("coordinates")
    a, b = line_fit()
    with (OLD / "data/choices.csv").open() as f:
        old = {(r["menu"], int(r["t"])): r for r in csv.DictReader(f)}
    assert primary == 2

    @lru_cache(None)
    def next_size(which, t, lo, hi):
        assert 0 < lo <= hi < t
        options = np.arange(lo, hi + 1)
        if which == 3:
            return int(options[np.abs(options - (a * t + b)).argmin()]), 1
        scores = coordinates(weights[which], np.column_stack((options, np.full(len(options), t))))
        i = int(np.abs(scores).argmax())
        return int(options[i]), 1 if scores[i] >= 0 else -1

    rows = []
    for name, target, left, right in tasks():
        # Only the evaluator constructs the exact answer.
        answer = [
            x for x in range(left, right + 1) if target % x == 0 and (target // x).bit_count() == 1
        ]
        assert len(answer) == 1
        for j, method in enumerate(["s0", "s1", "s2", "line"]):
            direct, sign = next_size(j, target, left, right)
            if (name, target) in old:
                assert direct == int(old[name, target][method])
            route = [target]
            orientation = 1
            cost = 0
            hit = None
            while route[-1] > left:
                now = route[-1]
                step, polarity = next_size(j, now, 1, now - 1)
                cost += now - 1
                orientation *= polarity
                route.append(step)
                if left <= step <= right:
                    hit = step
                    break
            rows.append(
                dict(
                    task=name,
                    t=target,
                    lo=left,
                    hi=right,
                    method=method,
                    truth=answer[0],
                    direct=direct,
                    sign=sign,
                    hit=hit or 0,
                    orientation=orientation,
                    cost=cost,
                    route=" ".join(map(str, route)),
                )
            )
    return rows


def main():
    rows = experiment()
    with (ROOT / "data/routes.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    counts = {}
    for label in dict.fromkeys(r["task"] for r in rows):
        counts[label] = {}
        for method in ("s0", "s1", "s2", "line"):
            group = [r for r in rows if r["method"] == method and r["task"] == label]
            counts[label][method] = dict(
                n=len(group),
                direct=sum(r["truth"] == r["direct"] for r in group),
                hit=sum(r["truth"] == r["hit"] for r in group),
                abstained=sum(r["hit"] == 0 for r in group),
                signed=sum(r["truth"] == r["hit"] and r["orientation"] == 1 for r in group),
                cost=sum(r["cost"] for r in group),
            )
        print(
            label,
            [(v["direct"], v["hit"], v["abstained"], v["signed"]) for v in counts[label].values()],
            flush=True,
        )
    print([r for r in rows if r["task"] == "gap" and r["t"] == 176])
    (ROOT / "data/routes.json").write_text(json.dumps(counts, indent=2) + "\n")


if __name__ == "__main__":
    main()
