"""Fit the blind sensor and its controls. Save all candidates before evaluation."""

import json

import numpy as np

from net import calibrate, fit, sensor
from world import CAL, DATA, TRAIN, WIRE, calibration, training


def save(name, values):
    (DATA / name).write_text(json.dumps(values, indent=2, sort_keys=True, allow_nan=False) + "\n")


def train():
    x, z, y = training()
    cal = calibration()
    models = fit(x, z, y)
    models["none"] = sensor(np.zeros((x.shape[1], x.shape[1])), 0.0)
    shuffle = np.random.default_rng(26001257)
    wrong = fit(x[shuffle.permutation(len(x))], z, y, ranks=(2,), affine=False)["rank2"]
    shuffled_x = cal[0][shuffle.permutation(len(cal[0]))]
    for name, m in models.items():
        calibrate(m, *cal)
    models["shuffled"] = calibrate(wrong, shuffled_x, cal[1])
    save("models.json", models)
    for name, m in models.items():
        print(name, m.get("converged"), m["thresholds"], m["half_gaps"])
    all_runs = []
    sizes = [64, 128, 256, 512, 1024, 2048, 8192]
    for trial in range(8):
        offset = 100 * (trial + 1)
        wire = WIRE + offset
        x, z, y = training(8192, TRAIN + offset, wire)
        cal = calibration(4096, CAL + offset, wire)
        for n in sizes:
            m = fit(x[:n], z[:n], y[:n], ranks=(2,), affine=False)
            raw = m["rank2"]
            compact = calibrate(m["compact"], *cal)
            all_runs.append(
                {
                    "trial": trial,
                    "wire": wire,
                    "n": n,
                    "converged": raw["converged"],
                    "loss": raw["loss"],
                    "thresholds": compact["thresholds"],
                    "bias": int(compact["bias"]),
                    "triangle": "".join(
                        "0+-"[int(k)] for k in np.array(compact["matrix"])[np.triu_indices(16)]
                    ),
                }
            )
    save("sizes.json", all_runs)


if __name__ == "__main__":
    train()
