"""Recheck every deployed policy and compare the gate to an independent finite solver."""

import csv
import json

import numpy as np

from audit import save
from calibrate_gate import frozen, independent
from controller import answer, channel_score, check, choose, policy, rows
from gate import rollout
from learn import decide, gate_weights
from moments import moments
from orbit import DATA, MODEL, score, training, world
from stress import check as stress_check
from tight import R
from witnesses import demonstration


def brute_force(lo, hi, negative, positive):
    # Consider every partition of the sorted distinct endpoints.
    # The conflict at a common endpoint cannot be avoided by assigning an equality.
    points = np.unique(np.r_[lo, hi])
    dp = [0]
    for j, right in enumerate(points):
        best = np.inf
        for i in range(j + 1):
            rows = (hi >= points[i]) & (lo <= right)
            if negative[rows].max() < positive[rows].min():
                best = min(best, dp[i] + 1)
        dp.append(best)
    return dp[-1] if np.isfinite(dp[-1]) else "refuse"


def finite():
    rng = np.random.default_rng(27001270)
    counts = {}
    for _ in range(2048):
        size = rng.integers(1, 11)
        lo = rng.integers(0, 20, size)
        hi = lo + rng.integers(0, rng.integers(1, 7), size)
        neg = rng.integers(-10, 10, size)
        pos = neg + rng.integers(rng.integers(0, 4), 13, size)
        truth = brute_force(lo, hi, neg, pos)
        assert independent(lo, hi, neg, pos)[0] == truth
        observations = np.stack([neg, pos], axis=1)[:, :, None]
        assert decide(lo, hi, observations) == truth
        counts[truth] = counts.get(truth, 0) + 1
    print("Endpoint comparisons", counts)
    episodes, _ = training()
    _, rounded = gate_weights()
    n, bad = rollout(rounded[None, :], episodes[:256])
    assert not bad.any()
    x = np.arange(episodes.shape[1])
    for j, example in enumerate(episodes[:256]):
        assert decide(x, x, example * 0.1) == n[0, j]
    for lo, hi, obs in [([], [], []), ([1], [0], [[[1], [2]]]), ([0], [2], [[[np.nan], [1]]])]:
        try:
            decide(lo, hi, obs)
        except ValueError:
            continue
        raise AssertionError("Invalid input was accepted")


def verify():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for steps in (2, 4, 8, 16):
        strips = moments(steps)
        assert (12 * sum(r[2] for r in strips) - 1).contains(0)
        assert (4 * sum(r[3] for r in strips) - 1).contains(0)
        assert all(a < 0 < b and c < 0 < d for *_, a, b, c, d in strips)
        assert abs(sum(a + b for *_, a, b, c, d in strips)) < R("1e-40")
        assert abs(sum(c + d for *_, a, b, c, d in strips)) < R("1e-40")
    x = world.cases(128, 27001272)[0]
    for v, s in zip(x, score(x, MODEL)):
        assert abs(float(channel_score(list(map(str, v)))) - s) < 1e-13
    stress = json.loads((DATA / "stress.json").read_text())
    bad = stress["original_failure"]
    result = stress_check(rows("policies")[stress["time"]], bad)
    assert result["signed_upper"] < 0
    with (DATA / "fresh.csv").open() as file:
        out = list(csv.DictReader(file))
    assert sum(int(r["tests"]) for r in out) == 6815744
    assert all(int(r["any_errors"]) == 0 and float(r["check_difference"]) < 1e-8 for r in out)
    records = []
    for r in frozen():
        t = r["time"]
        m = rows("policies")[t]
        assert r["learned"] == m["learned"] == m["sample_minimum"]
        proofs = [check(t, clean) for clean in (False, True)]
        sizes = [p["messages"] if p else "refuse" for p in proofs]
        assert sizes[0] == r["learned"]
        demo = rows("witnesses")[t]
        assert demo == demonstration(rows("lower")[t], rows("noisy").get(t, {}).get("nodes"))
        z = demo["readings"]
        scores = [v["score"] for v in z]
        obs = np.array([[v["negative"], v["positive"]] for v in z])[:, :, None]
        assert decide(scores, scores, obs) == sizes[0]
        if proofs[0]:
            deployed = policy(t, False)
            codes = [choose(str(value), deployed) for value in scores]
            assert codes == list(range(sizes[0]))
            for code, example in zip(codes, z):
                assert answer(code, str(example["negative"]), deployed) == "below"
                assert answer(code, str(example["positive"]), deployed) == "above"
            for j, c in enumerate(deployed["cuts"]):
                assert choose(str(c), deployed) == j + 1
        records.append(
            {
                "time": t,
                "raw": r["raw"],
                "frozen": r["learned"],
                "noisy": sizes[0],
                "exact": sizes[1],
                "bits": (sizes[0] - 1).bit_length() if proofs[0] else "",
                "calibration": ("dense" if t == stress["time"] else "first")
                if proofs[0]
                else "none",
                "verified_margin": proofs[0]["margin"] if proofs[0] else "",
            }
        )
    print("Raw agreement", sum(m["raw"] == m["noisy"] for m in records), "of", len(records))
    print("Rounded agreement", sum(m["frozen"] == m["noisy"] for m in records), "of", len(records))
    save("summary", records)


if __name__ == "__main__":
    finite()
    verify()
