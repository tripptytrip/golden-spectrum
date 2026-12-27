"""Score frozen partitions and fit robust decoder margins without revising a message count."""

import hashlib
import json

import numpy as np

from orbit import DATA, calibrate
from propose import examples, library


def frozen():
    path = DATA / "predictions.json"
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == (DATA.parent / "predictions.sha256").read_text().split()[0]
    )
    return json.loads(path.read_text())


def margin(low, high, neg, pos, cuts):
    if cuts is None:
        return None
    gaps = []
    for a, b in zip([-np.inf, *cuts], [*cuts, np.inf]):
        use = (low <= b) & (high >= a)
        gaps.append((pos[use].min() - neg[use].max()) / 2)
    return float(min(gaps))


def independent(low, high, neg, pos):
    # Greedily stab required separation gaps in order of their right endpoints.
    # A fresh gap starts with every row whose v_i is still active.
    idx = np.argsort(low)
    low, high, neg, pos = [v[idx] for v in (low, high, neg, pos)]
    active = np.ones(len(low), bool)
    pairs = []
    while True:
        upper = np.minimum.accumulate(np.where(active, pos, np.inf))
        lower = np.maximum.accumulate(np.where(active, neg, -np.inf))
        j = np.flatnonzero(upper <= lower)
        if not len(j):
            return 1 + len(pairs), pairs
        k = j[0]
        choose = active.copy()
        choose[k + 1 :] = False
        i = np.argmin(np.where(choose, pos, np.inf))
        m = np.argmax(np.where(choose, neg, -np.inf))
        assert pos[i] <= neg[m]
        a, b = sorted([i, m])
        if high[a] >= low[b]:
            return "refuse", pairs + [[int(idx[a]), int(idx[b])]]
        pairs.append([int(idx[a]), int(idx[b])])
        active = high >= low[k]


def tune():
    lib = library()
    lo, hi = lib[:2]
    records = []
    for item in frozen():
        r = examples(lib, item["time"])
        neg, pos = r[:, 0].max(1), r[:, 1].min(1)
        best, proof = independent(lo, hi, neg, pos)
        assert best == item["learned"]
        row = {
            "time": item["time"],
            "learned": item["learned"],
            "sample_minimum": best,
            "raw": item["raw"],
            "raw_margin": margin(lo, hi, neg, pos, item["raw_cuts"]),
            "learned_margin": margin(lo, hi, neg, pos, item["cuts"]),
            "necessary_cuts": proof,
        }
        if best != "refuse":
            params = calibrate.plan(lo, hi, neg, pos, item["learned"])
            assert len(params["thresholds"]) == best
            row.update(params)
        records.append(row)
        print(row["time"], best, row.get("empirical_min", "-"), flush=True)
    (DATA / "policies.json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    tune()
