"""Lower bounds against any encoder of the learned, noisy scalar."""

import json

import numpy as np

from orbit import DATA, certify, world
from propose import DT

# isort: split
from adversary import margin
from eccentric import E, R, tube


def grid(size=131073):
    phases = np.linspace(-1.45, 1.45, size)
    s = 1 - world.LIMIT * np.cos(phases)
    centre = (s - 1) ** 2 * (s + 2) / s + 2 * world.LIMIT * np.sin(phases)
    norm = np.sqrt(2 + centre)
    radius = 4 * np.sqrt(2) * world.NOISE
    lo, hi = (norm - radius) ** 2 - 2, (norm + radius) ** 2 - 2
    assert np.all(np.diff(lo) > 0) and np.all(np.diff(hi) > 0)
    return phases, centre, lo, hi


def search(time):
    phase, score, low, high = grid()
    small = np.searchsorted(high, score)
    large = np.searchsorted(low, score) - 1
    side = np.array([-1.0, 1.0])[:, None]
    n, p = world.readings(
        world.LIMIT,
        phase,
        side,
        0.95 * side * world.H,
        -side * world.U,
        float(time),
        side * DT,
        steps=10,
    )
    # Each score can be hit by two different physical systems.
    # Use whichever end offers a stronger obstruction.
    left = np.where(n[small] > n[large], small, large)
    right = np.where(p[large] < p[small], large, small)
    neg, pos = n[left], p[right]

    def witness(j):
        return {
            "score": float(score[j]),
            "negative": float(phase[left[j]]),
            "positive": float(phase[right[j]]),
        }

    k = np.argmin(pos - neg)
    if pos[k] <= neg[k]:
        return "impossible", [witness(k)]
    order = pos.argsort()
    cumulative = np.maximum.accumulate(neg[order])

    def chain(delta):
        out = []
        i = 0
        while i < len(order):
            j = order[i]
            out.append(witness(j))
            i = np.searchsorted(cumulative, pos[j] + delta)
        return out

    count = len(chain(0))
    a, b = 0.0, 1.0
    for _ in range(36):
        mid = (a + b) / 2
        if len(chain(mid)) == count:
            a = mid
        else:
            b = mid
    return count, chain(a)


def reachable(phase, score):
    # Rotate d+w onto the diagonal. Move both sums by the same amount.
    sn, cs = R(str(phase)).sin_cos()
    s = 1 - E * cs
    norm2 = 2 + (s - 1) ** 2 * (s + 2) / s + 2 * E * sn
    error = abs(((2 + R(str(score))) / 2).sqrt() - (norm2 / 2).sqrt()) / 4
    assert error < R(".00001")
    return float(error.upper())


def check(time, count, nodes, steps):
    assert __debug__
    tube()
    certify.decode(certify.selected())
    assert R(time) + R("3e-10") < R(".011491") and R(time) > R("3e-10")
    assert len({r["score"] for r in nodes}) == len(nodes) == (1 if count == "impossible" else count)
    previous = []
    gaps = []
    noise = []
    for r in nodes:
        for k in ("positive", "negative"):
            noise.append(reachable(r[k], r["score"]))
        plus = margin(1, r["positive"], time, "3e-10", 0, steps)
        neg = -margin(-1, r["negative"], time, "-3e-10", 0, steps)
        for prior in previous if count != "impossible" else [plus]:
            diff = neg - prior
            if not 0 < diff < 1:
                return None
            gaps.append(float(diff.lower()))
        previous.append(plus)
    return {"gap": min(gaps), "noise": max(noise), "pairs": len(gaps), "steps": steps}


def run():
    items = []
    for m in json.loads((DATA / "lower.json").read_text()):
        time = m["time"]
        if time not in (".009528", ".0095285", ".0096", ".00965", ".00966"):
            continue
        count, nodes = search(time)
        for steps in (16, 64, 256, 1024, 4096):
            result = check(time, count, nodes, steps)
            if result:
                break
        assert result
        print(time, count, result, flush=True)
        items.append(dict(time=time, count=count, nodes=nodes, **result))
    (DATA / "noisy.json").write_text(json.dumps(items, indent=2) + "\n")


if __name__ == "__main__":
    run()
