"""Search for disjoint threshold intervals. Then prove all pair collisions independently."""

import json

import numpy as np

from orbit import DATA, world

# isort: split
from adversary import margin
from eccentric import R, tube


def search(time, phase_count=65536, clock=3e-10):
    phi = np.linspace(-np.pi, np.pi, phase_count, endpoint=False)
    y = np.array([-1.0, 1.0])[:, None]
    neg, pos = world.readings(
        world.LIMIT, phi, y, 0.95 * y * world.H, -y * world.U, float(time), y * clock, steps=10
    )
    k = np.argmin(pos - neg)
    if pos[k] <= neg[k]:
        return "impossible", [float(phi[k])], float(neg[k] - pos[k])
    order = pos.argsort()
    n = np.maximum.accumulate(neg[order])

    def chain(gap):
        out = []
        i = 0
        while i < len(phi):
            j = order[i]
            out.append(float(phi[j]))
            i = np.searchsorted(n, pos[j] + gap)
        return out

    base = chain(0)
    if len(base) == 1:
        return 1, [], 0.0
    a, b = 0.0, 1.0
    for _ in range(36):
        mid = (a + b) / 2
        if len(chain(mid)) == len(base):
            a = mid
        else:
            b = mid
    return len(base), chain(a), float(a)


def check(time, demand, phases, steps, dt="3e-10"):
    tube()
    assert R(time) + R(dt) < R(".011491") and R(time) > R(dt) > 0
    if demand == 1:
        return 0.0
    assert len(phases) == (1 if demand == "impossible" else demand)
    previous = []
    bounds = []
    for p in phases:
        plus = margin(1, p, time, dt, 0, steps)
        neg = -margin(-1, p, time, "-" + dt, 0, steps)
        if demand == "impossible":
            previous.append(plus)
        for prior in previous:
            diff = neg - prior
            if not 0 < diff < 1:
                return None
            bounds.append(float(diff.lower()))
        previous.append(plus)
    return min(bounds)


def run():
    evidence = []
    for m in json.loads((DATA / "policies.json").read_text()):
        time = m["time"]
        demand, phases, gap = search(time)
        for steps in (16, 64, 256, 1024, 4096):
            limit = check(time, demand, phases, steps)
            if limit is not None:
                break
        row = {
            "time": time,
            "count": demand,
            "phases": phases,
            "search_gap": gap,
            "verified": limit is not None,
            "steps": steps,
            "gap": limit,
        }
        evidence.append(row)
        print(time, m["learned"], demand, steps, gap, limit, flush=True)
    (DATA / "lower.json").write_text(json.dumps(evidence, indent=2) + "\n")


if __name__ == "__main__":
    run()
