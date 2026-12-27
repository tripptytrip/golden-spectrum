"""Apply the frozen policies to new calibrations. No count labels or proofs here."""

import json

import numpy as np

from audit import save
from learn import gate_weights, scan, sensor_view
from orbit import DATA, MODEL, calibrate, world

DT = 3e-10
TIMES = [
    ".00938",
    ".00939",
    ".0094",
    ".00945",
    ".0095",
    ".00952",
    ".009526",
    ".009527",
    ".0095275",
    ".009528",
    ".0095285",
    ".009529",
    ".00953",
    ".00954",
    ".00955",
    ".00956",
    ".00957",
    ".00958",
    ".00959",
    ".0096",
    ".00961",
    ".00962",
    ".00963",
    ".00964",
    ".00965",
    ".00966",
    ".00967",
    ".00968",
]


def library(n=32768, seed=27001230):
    first = world.cases(n, seed)
    second = world.cases(n, seed + 1, edge=True)
    x, e, p = (np.concatenate(xs) for xs in zip(first, second))
    low, high = calibrate.ranges(x, MODEL)
    extra = np.random.default_rng(seed + 2).uniform(0, 0.12, (2 * n, 2, 2, 2))
    return low, high, e, p, extra


def examples(lib, time):
    _low, _high, e, p, extras = lib
    s = np.array([-1.0, 1.0])[None, :, None]
    clock = np.array([-DT, DT])[None, None, :]
    r = world.readings(
        e[:, None, None],
        p[:, None, None],
        s,
        0.95 * world.H * s,
        -world.U * s,
        float(time),
        clock,
        steps=8,
    )
    return np.concatenate((r[..., None], r[..., None] + s[..., None] * extras), axis=-1).reshape(
        len(e), 2, 6
    )


def propose():
    w, v = gate_weights()
    lib = library()
    lo, hi, _e, _p, _ = lib
    runs = []
    sizes = []
    for time in TIMES:
        observations = examples(lib, time)
        data = sensor_view(lo, hi, observations)
        raw, _ = scan(data, w)
        compact, ids = scan(data, v)

        def num(cuts):
            return len(cuts) + 1 if cuts is not None else "refuse"

        # A single score interval can already defeat a threshold. Use the learned gate
        # on one row too when asking if the operating point itself admits a policy.
        singleton = np.any(data[2] @ v[:6] + v[6] >= 0)
        if singleton:
            compact = None
        runs.append(
            {
                "time": time,
                "raw": num(raw),
                "learned": num(compact),
                "indices": ids,
                "cuts": compact,
                "raw_cuts": raw,
            }
        )
        print(time, num(raw), num(compact), flush=True)
        if time in (".009527", ".009528", ".009529", ".00953"):
            for n in (32, 128, 512, 2048, 8192, 32768):
                for i in range(min(32, 32768 // n)):
                    select = np.r_[i * n : (i + 1) * n, 32768 + i * n : 32768 + (i + 1) * n]
                    cut, _ = scan(sensor_view(lo[select], hi[select], observations[select]), v)
                    sizes.append({"time": time, "orbits": 2 * n, "repeat": i, "messages": num(cut)})
    (DATA / "predictions.json").write_text(json.dumps(runs, indent=2) + "\n")
    save("sample_sizes", sizes)


if __name__ == "__main__":
    propose()
