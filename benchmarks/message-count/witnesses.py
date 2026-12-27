"""Feed a small, deliberately selected set of conflicting readings to the frozen gate."""

import json

import numpy as np

from learn import gate_weights, scan, sensor_view
from noisy import reachable
from orbit import DATA, world
from propose import DT

# isort: split
from adversary import margin


def demonstration(m, nodes):
    # The search for these settings used the physical equations and lower proofs.
    time = m["time"]
    if not nodes:
        nodes = []
        for p in m["phases"] or [0.0]:
            s = 1 - world.LIMIT * np.cos(p)
            score = (s - 1) ** 2 * (s + 2) / s + 2 * world.LIMIT * np.sin(p)
            nodes.append({"positive": p, "negative": p, "score": float(score)})
    nodes = sorted(nodes, key=lambda x: x["score"])
    reads = []
    certs = []
    for row in nodes:
        s = np.array([-1, 1])
        phases = [row[k] for k in ("negative", "positive")]
        for p in phases:
            reachable(p, row["score"])
        n, p = world.readings(
            world.LIMIT,
            np.array(phases),
            s,
            0.95 * s * world.H,
            -s * world.U,
            float(time),
            s * DT,
            steps=16,
        )
        reads.append({"score": row["score"], "negative": float(n), "positive": float(p)})
        plus = margin(1, phases[1], time, "3e-10", 0, 128)
        minus = -margin(-1, phases[0], time, "-3e-10", 0, 128)
        if m["count"] == "impossible":
            assert 0 < minus - plus < 1
        else:
            assert plus > minus
            for prior in certs:
                assert 0 < prior - plus < 1
        certs.append(minus)
    obs = np.array([[r["negative"], r["positive"]] for r in reads])[:, :, None]
    score = np.array([r["score"] for r in reads])
    view = sensor_view(score, score, obs)
    _, gate = gate_weights()
    cuts, _ = scan(view, gate)
    count = "refuse" if np.any(view[2] @ gate[:6] + gate[6] >= 0) else len(cuts) + 1
    return {"time": time, "messages": count, "readings": reads}


def run():
    selected = {row["time"]: row["nodes"] for row in json.loads((DATA / "noisy.json").read_text())}
    displays = []
    for m in json.loads((DATA / "lower.json").read_text()):
        proof = demonstration(m, selected.get(m["time"]))
        print(m["time"], proof["messages"], flush=True)
        displays.append(proof)
    result = json.loads((DATA / "predictions.json").read_text())
    assert [r["messages"] for r in displays] == [r["learned"] for r in result]
    (DATA / "witnesses.json").write_text(json.dumps(displays, indent=2) + "\n")


if __name__ == "__main__":
    run()
