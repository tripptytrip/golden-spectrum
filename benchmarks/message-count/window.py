"""Three-way obstructions throughout the transition, allowing the specified clock tolerance."""

import json
from itertools import combinations

from noisy import reachable
from orbit import DATA, certify
from tight import cover

# isort: split
from eccentric import E, R, U, enclose, h, norm, tube
from messages import verify as continuation


def history(side, phase, t, steps):
    # Use the midpoint of the actual exposure as the disturbance switch.
    # The instrument's tilt remains fixed to the scheduled time.
    lag = side * R("3e-10")
    stop = t + lag
    assert 0 < stop < R(".011491")
    base, average = enclose(E, R(str(phase)), steps, side, stop, True)
    v = -side * U + stop * average
    return side * ((base + R(".25")) * norm(stop / 2) / norm(t / 2) - R(".25")) + lag * v / (
        2 * h * norm(t / 2)
    )


def check(early, late, exact, steps):
    assert __debug__
    tube()
    certify.decode(certify.selected())
    if exact:
        nodes = [{"positive": p, "negative": p} for p in ("1.2158", ".0047", "-1.1912")]
    else:
        nodes = json.loads((DATA / "noisy.json").read_text())[0]["nodes"]
        for node in nodes:
            for side in ("positive", "negative"):
                reachable(node[side], node["score"])
        assert len({node["score"] for node in nodes}) == 3
    t = R(early).union(R(late))
    reports = [
        (history(1, node["positive"], t, steps), history(-1, node["negative"], t, steps))
        for node in nodes
    ]
    gaps = [b[1] - a[0] for a, b in combinations(reports, 2)]
    assert len(gaps) == 3
    result = {
        "early": early,
        "late": late,
        "exact": exact,
        "steps": steps,
        "minimum": min(float(g.lower()) for g in gaps),
        "maximum": max(float(g.upper()) for g in gaps),
    }
    print(result, flush=True)
    assert all(0 < g < 1 for g in gaps)
    return result


def contrast():
    a, b = ".0095279", ".0095285"
    t = R(a).union(R(b))
    tube()
    diff = history(-1, "-1.1912", t, 64) - history(1, "1.2158", t, 64)
    assert 0 < diff < 1
    results = []
    for key, when, noise in [("policies", ".009528", ".00001"), ("precision", b, "0")]:
        policy = next(
            r for r in json.loads((DATA / f"{key}.json").read_text()) if r["time"] == when
        )
        upper = cover({**policy, "time": a}, noise=noise, until=b)
        assert upper["messages"] == (3 if noise == ".00001" else 2)
        results.append(
            dict(early=a, late=b, noise=noise, fit=when, lower_gap_two=float(diff.lower()), **upper)
        )
    return results


if __name__ == "__main__":
    results = [check(".0095279", ".009529", False, 512), check(".0095286", ".009529", True, 512)]
    continuation()
    (DATA / "window.json").write_text(
        json.dumps({"lower": results, "contrast": contrast()}, indent=2) + "\n"
    )
