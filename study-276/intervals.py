"""Optional paired rule bootstrap. Requires NumPy. Uses only the public CSV."""

import csv
from pathlib import Path

import numpy as np

with (Path(__file__).parent / "evidence/by-rule.csv").open(
    encoding="utf-8", newline=""
) as stream:
    all_rows = list(csv.DictReader(stream))
groups = ["beyond", "combined", "additional", "single"]
for sample in ["random", "block"]:
    rows = sorted(
        (r for r in all_rows if r["sample"] == sample), key=lambda x: int(x["rule"])
    )
    rng = np.random.default_rng(276)
    weights = np.zeros((10000, len(rows)))
    for group in groups:
        ids = [i for i, r in enumerate(rows) if r["stratum"] == group]
        weights[:, ids] = rng.multinomial(
            len(ids), np.ones(len(ids)) / len(ids), size=len(weights)
        )

    def field(k):
        return np.array([float(r[k]) for r in rows])

    def show(title, a, b, base="conflicts"):
        delta = field(a) - field(b)
        denom = field(base)
        sampled = weights @ denom
        ok = sampled > 0
        q = np.quantile((weights @ delta)[ok] / sampled[ok], [0.025, 0.975])
        print(
            f"{sample} · {title} {delta.sum() / denom.sum():.6f} [{q[0]:.6f}, {q[1]:.6f}]"
        )

    show("Capture gain", "neural_captured", "counts_captured")
    show("Brier difference", "neural_squared_error", "counts_squared_error", "eligible")
    show("Price saved vs counts", "counts_price", "neural_price")
    show("Price saved vs undivided", "undivided_price", "neural_price")
    if sample == "random":
        show("Shuffle penalty", "shuffled_neural", "neural_price")
        show("Shuffled excess over cheapest", "shuffled_neural", "shuffled_cheapest")
