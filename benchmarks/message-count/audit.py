"""Independent checks of training exposure, candidate gates, and finite-sample minima."""

import csv
from itertools import product

import numpy as np

from gate import rollout
from learn import gate_weights
from orbit import DATA, training


def save(name, records):
    with (DATA / (name + ".csv")).open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=records[0], lineterminator="\n")
        out.writeheader()
        out.writerows(records)


def exact_small(readings):
    """Dynamic programming over all contiguous blocks, for the eight-row training data only."""
    neg = readings[:, :, 0].max(2)
    pos = readings[:, :, 1].min(2)
    n, length = neg.shape
    dp = np.full((n, length + 1), length + 1, dtype=int)
    dp[:, 0] = 0
    for last in range(1, length + 1):
        for j in range(last):
            valid = neg[:, j:last].max(1) < pos[:, j:last].min(1)
            dp[valid, last] = np.minimum(dp[valid, last], dp[valid, j] + 1)
    return dp[:, -1]


def audit():
    episodes, _times = training()
    exact = exact_small(episodes)
    raw, simple = gate_weights()
    counts, bad = rollout(np.array([raw, simple]), episodes)
    out = []
    for label, idx in [
        ("training", np.arange(len(exact)) < 14336),
        ("validation", np.arange(len(exact)) >= 14336),
    ]:
        for k in np.unique(exact[idx]):
            chosen = idx & (exact == k)
            out.append(
                {
                    "panel": label,
                    "minimum": k,
                    "episodes": chosen.sum(),
                    "raw_errors": bad[0, chosen].sum(),
                    "raw_exact": ((counts[0, chosen] == k) & ~bad[0, chosen]).sum(),
                    "integer_errors": bad[1, chosen].sum(),
                    "integer_exact": ((counts[1, chosen] == k) & ~bad[1, chosen]).sum(),
                }
            )
    print(out, flush=True)
    save("exposure", out)
    # Enumerate integer gates by rollout reward only. The DP outputs are not used here.
    allw = np.array(list(product([-1, 0, 1], repeat=7)))
    records = []
    for i in range(0, len(allw), 64):
        w = allw[i : i + 64]
        total = np.zeros(len(w), int)
        failures = np.zeros(len(w), int)
        for j in range(0, 14336, 256):
            number, error = rollout(w, episodes[j : j + 256])
            total += number.sum(1)
            failures += error.sum(1)
        for row, n, f in zip(w, total, failures):
            records.append(
                {"weights": " ".join(map(str, row)), "messages": n, "errors": f, "cost": n + 9 * f}
            )
    records.sort(key=lambda r: r["cost"])
    print(records[:4])
    save("integer_search", records)


if __name__ == "__main__":
    audit()
