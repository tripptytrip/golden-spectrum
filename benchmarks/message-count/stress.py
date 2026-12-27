"""Probe the least protected sector and try a denser calibration without changing the gate."""

import json

import numpy as np

from calibrate_gate import independent
from learn import gate_weights, scan, sensor_view
from noisy import grid, reachable
from orbit import DATA, calibrate, certify, world
from propose import DT

# isort: split
from adversary import margin
from eccentric import R, tube


def check(m, w):
    tube()
    certify.decode(certify.selected())
    assert R(m["time"]) + R("3e-10") < R(".011491") and R(m["time"]) > R("3e-10")
    phase, score, side = w["phase"], w["score"], w["side"]
    assert side in [1, -1]
    noise = reachable(phase, score)
    idx = sum(R(str(score)) > R(str(cut)) for cut in m["cuts"])
    assert all(R(str(score)) > R(str(v)) or R(str(score)) < R(str(v)) for v in m["cuts"])
    value = margin(
        side, phase, m["time"], "3e-10" if side == 1 else "-3e-10", m["thresholds"][idx], 256
    )
    assert value < 0
    return {"threshold": m["thresholds"][idx], "noise": noise, "signed_upper": float(value.upper())}


def run():
    m = next(r for r in json.loads((DATA / "policies.json").read_text()) if r["time"] == ".00966")
    phase, _score, low, high = grid()
    neg, pos = calibrate.targets(world.LIMIT, phase, float(m["time"]), DT)
    q = np.array(m["thresholds"])
    s = np.array([-1, 1])
    # Retreat a little from exact extreme errors to leave room for decimal rounding.
    values = np.array([high - 1e-10, low + 1e-10])
    gaps = (np.array([neg, pos]) - q[np.searchsorted(m["cuts"], values)]) * s[:, None]
    i, j = np.unravel_index(gaps.argmin(), gaps.shape)
    w = {"phase": float(phase[j]), "score": float(values[i, j]), "side": int(s[i])}
    w.update(check(m, w))
    print(w, flush=True)
    _, gate = gate_weights()
    segments, _ = scan(sensor_view(low, high, np.stack([neg, pos], axis=1)[:, :, None]), gate)
    learned = len(segments) + 1
    assert independent(low, high, neg, pos)[0] == learned
    result = dict(
        time=m["time"],
        learned=learned,
        original_failure=w,
        **calibrate.plan(low, high, neg, pos, learned),
    )
    print(learned, result["empirical_min"], flush=True)
    (DATA / "stress.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    run()
