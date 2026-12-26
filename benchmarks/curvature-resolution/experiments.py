"""Separate forecasts, verification against the measured order and perturbation checks."""

import numpy as np

from source import physics

# isort: split
from compare import same_order

from fronts import reconstruct, turn
from margins import disturb, half_margin, sparse
from probes import square
from survival import (
    brute,
    components,
    estimate,
    opened,
    probabilities,
    repeats,
    shortcut,
    verify,
    widths,
)


def quality(raw, r, z, offset, cycle):
    """Score conditional on the recorded complete wrong order having full arc growth."""
    c = opened(cycle)
    if c is None:
        return None
    n = len(z)
    h = n // 4
    angle, K, B, drift, bend = components(raw, r, n)
    a = angle - offset
    four = square(z, a, 4)[0]
    eight, phase = square(z, a, 8)
    twelve = square(z, a, 12)[0]
    fixed = square(z, 0.0, 8)[0]
    models = {"axis": drift * 0, "bend": bend, "drift": drift, "both": drift + bend}
    predicted = {key: estimate(a, v) for key, v in models.items()}
    # Restore all labels only for evaluating the claims about the recorded order.
    d, mid = repeats(c)
    found = brute(c)
    mask, last = verify(c, d, mid, found)
    assert len(found) == 1 + int(mask).bit_count() + int(last > 0)
    truth = int(bool(mask & h))
    target = int((mid[h - 1] - h + 1) // 2 % h) if truth else -1
    data = {
        "perfect": int(not d.any()),
        "marked": int(np.count_nonzero(d)),
        "odd": int(np.count_nonzero(d[1::2])),
        "mixed": int(shortcut(d) is None),
        "odd_depth": max((min(j, n - j) for j in range(1, n, 2) if d[j]), default=0),
        "mask": mask,
        "last": last,
        "shared": len(found),
        "K": K,
        "B": B,
        "quarter": truth,
        "phase": target,
        "four": four,
        "eight": eight,
        "twelve": twelve,
        "fixed": fixed,
        "eight_phase": phase,
    }
    for key, (q, f, g) in predicted.items():
        data[key + "_moves"] = int(f == mask)
        data[key + "_profile"] = int(f == mask and g == last)
        data[key + "_order"] = int(
            ((q - mid) % (2 * n) == 0).all() or ((q - mid[::-1] - n) % (2 * n) == 0).all()
        )
        data[key + "_quarter"] = int(bool(f & h))
    data["predicted_mask"] = predicted["both"][1]
    data["predicted_last"] = predicted["both"][2]
    data["opening"] = int(c[0])
    data["first"] = int((c[1] - c[0] + 1) % n - 1)
    data["signed_steps"] = " ".join(str(j * d[j]) for j in np.flatnonzero(d))
    return data


def read(reader, z, primary):
    actual, info = reader.kind(z)
    c = info[0] if actual == 2 else None
    preds = {}
    if primary:
        for k in [64, 128, 256]:
            a = sparse(z, k)
            status, detail = reader.kind(a)
            preds[f"class_{k}"] = status
            preds[f"order_{k}"] = int(actual == 2 and status == 2 and same_order(c, detail[0]))
            preds[f"error_{k}"] = float(np.max(np.linalg.norm(z - a, axis=1)))
    return actual, c, preds


def certificate(raw, z, cycle):
    """Check the label-aware two-front construction against the anonymous reader."""
    fast = physics.reduce(raw)[3]
    result = reconstruct(z, fast)
    if result is None:
        return {"recovered": 0}
    order, step, (limit, tri) = result
    assert cycle is not None and same_order(cycle, order)
    radius, axis = half_margin(z, order)
    x, y = np.split((z[order] - z.mean(0)) @ axis, 2)
    gap = x.min() - y.max()
    assert np.isclose(gap, 2 * radius, rtol=1.0e-6, atol=2.0e-12) and radius + 1.0e-12 >= limit
    for f in (0.9, 1.1):
        zz = disturb(z, tri, f)
        assert (turn(*z[tri]) * turn(*zz[tri]) > 0) == (f < 1)
    # Every alternative half splits at two gaps. Either pair of neighbours
    # bounds its margin above by half their distance.
    lengths = np.linalg.norm(z[order] - z[np.roll(order, 1)], axis=1)
    bound = 0.5 * np.minimum(*np.split(lengths, 2))
    rank = 1
    for j in np.flatnonzero(bound[1:] > radius) + 1:
        rank += int(half_margin(z, np.roll(order, -j))[0] > radius)
    return {
        "recovered": 1,
        "step": step,
        "radius_order": limit,
        "radius_half": radius,
        "ratio": radius / limit,
        "rank": rank,
        "weak_triangle": " ".join(map(str, tri)),
    }


def phase_rows(group, raw, r, n):
    _, _, _, drift, bend = components(raw, r, n)
    choices = {"drift": drift, "bend": bend, "both": drift + bend}
    probs = {key: probabilities(q) for key, q in choices.items()}
    for i, h in enumerate(widths(n)):
        yield {
            "h": h,
            "successes": sum(int(bool(row["mask"] & h)) for row in group),
            "predicted": sum(int(bool(row["predicted_mask"] & h)) for row in group),
            **{k: float(v[i]) for k, v in probs.items()},
        }
