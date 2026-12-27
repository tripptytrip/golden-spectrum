"""Counterfactual benchmark. Give the encoder the exact binary parameters."""

import json

import numpy as np

from orbit import DATA, world
from propose import DT


def ideal_fit(time, size=131072):
    phase = np.linspace(-np.pi, np.pi, size, endpoint=False)
    side = np.array([-1.0, 1.0])[:, None]
    neg, pos = world.readings(
        world.LIMIT,
        phase,
        side,
        0.95 * side * world.H,
        -side * world.U,
        float(time),
        side * DT,
        steps=12,
    )
    order = neg.argsort()
    lower = neg[order]
    upper = np.minimum.accumulate(pos[order][::-1])[::-1]

    def cover(slack, limit):
        i = 0
        out = []
        while i < size:
            if len(out) >= limit:
                return None
            q = upper[i] - slack
            out.append(round(float(q), 12))
            j = np.searchsorted(lower, q - slack, side="right")
            if j <= i:
                return None
            i = j
        return out

    first = cover(0, size)
    assert first
    count = len(first)
    a, b = 0.0, 1.0
    for _ in range(42):
        mid = (a + b) / 2
        if cover(mid, count) is None:
            b = mid
        else:
            a = mid
    return {"time": time, "thresholds": cover(a, count), "sample_margin": a}


def run():
    result = []
    for m in json.loads((DATA / "noisy.json").read_text()):
        fit = ideal_fit(m["time"])
        result.append(fit)
        print(fit["time"], len(fit["thresholds"]), fit["sample_margin"], flush=True)
    (DATA / "ideal.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    run()
