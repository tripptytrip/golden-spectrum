"""Fit and save the gate before the physical evaluations."""

import hashlib
import json

import numpy as np

from gate import rollout, train
from orbit import DATA, training


def fit():
    readings, _ = training()
    work, validation = readings[:14336], readings[14336:]
    fields = []
    for seed in range(27001210, 27001218):
        w, trace = train(work, seed)
        rounded = np.rint(w / abs(w).max()).astype(int)
        n, bad = rollout(np.array([w, rounded]), validation)
        costs = (n + 9 * bad).mean(1)
        print(seed, np.round(w, 4), rounded, costs, bad.sum(1), flush=True)
        fields.append(
            {
                "seed": seed,
                "weights": w.tolist(),
                "integer": rounded.tolist(),
                "costs": costs.tolist(),
                "failed": bad.sum(1).tolist(),
                "trace": trace,
            }
        )
    choice = int(np.argmin([m["costs"][0] for m in fields]))
    output = DATA / "gates.json"
    output.write_text(json.dumps({"choice": choice, "runs": fields}, indent=2) + "\n")
    print("Selected by held-out raw cost", choice)
    print(hashlib.sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    fit()
