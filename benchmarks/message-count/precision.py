"""Apply the unchanged gate to ideal channel readings and denser calibration near the transition."""

import json

import numpy as np

from learn import gate_weights, scan, sensor_view
from noisy import grid
from orbit import DATA, calibrate, world
from propose import DT
from tight import cover


def fit(pair):
    time, noise = pair
    phase, score, low, high = grid(262145)
    if float(noise) == 0:
        low = high = score
    neg, pos = calibrate.targets(world.LIMIT, phase, float(time), DT)
    _, gate = gate_weights()
    sections, _ = scan(sensor_view(low, high, np.stack([neg, pos], axis=1)[:, :, None]), gate)
    learned = len(sections) + 1
    result = dict(
        time=time, noise=noise, learned=learned, **calibrate.plan(low, high, neg, pos, learned)
    )
    print(time, noise, learned, result["empirical_min"], flush=True)
    result["bound"] = cover(result, noise=noise)
    return result


if __name__ == "__main__":
    from multiprocessing import Pool

    pairs = [(m["time"], "0") for m in json.loads((DATA / "noisy.json").read_text())]
    pairs.append((".0095278", ".00001"))
    with Pool(6) as pool:
        out = pool.map(fit, pairs)
    (DATA / "precision.json").write_text(json.dumps(out, indent=2) + "\n")
