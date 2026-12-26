"""Explore extra thresholds using new calibration data and the same two learned sums."""

import json

import numpy as np

from evaluate import verify
from world import DATA, NOISE, H, U, cases, readings


def integer_factors(model):
    """Exact rank-one blocks in an integer matrix. No use of the input layout."""
    A = np.array(model["matrix"], int)
    rows = []
    while A.any():
        i = np.flatnonzero(np.diag(A) > 0)[0]
        assert A[i, i] == 1
        rows.append(A[i].copy())
        A -= np.outer(rows[-1], rows[-1])
    W = np.array(rows)
    assert len(W) == 2 and np.array_equal(W.T @ W, model["matrix"])
    return W


def sample(n=32768):
    a = cases(n, 26001262)
    b = cases(n, 26001263, edge=True)
    return tuple(np.concatenate(v) for v in zip(a, b))


def ranges(x, model, noise=NOISE):
    W = integer_factors(model)
    value = abs(x @ W.T)
    radius = abs(W).sum(1) * noise
    low = (np.maximum(value - radius, 0) ** 2).sum(1) + model["bias"]
    high = ((value + radius) ** 2).sum(1) + model["bias"]
    return low, high


def targets(e, p, t, dt):
    s = np.array([1.0, -1.0])[:, None, None]
    errors = dt * np.array([1.0, -1.0])[None, :, None]
    z = readings(e, p, s, 0.95 * H * s, -U * s, t, errors)
    return np.max(z[1], axis=0), np.min(z[0], axis=0)


def plan(low, high, neg, pos, groups):
    # A score-ordered partition with maximum empirical minimum margin.
    order = np.argsort(low)
    low, high, neg, pos = [a[order] for a in (low, high, neg, pos)]
    knots = np.unique(np.r_[low, high])

    def feasible(slack):
        cuts = []
        thresholds = []
        start = -np.inf
        for _ in range(groups):
            use = high >= start
            lo = np.maximum.accumulate(np.where(use, neg, -np.inf))
            hi = np.minimum.accumulate(np.where(use, pos, np.inf))
            failures = np.flatnonzero(hi - lo < 2 * slack)
            if not len(failures):
                thresholds.append(float((hi[-1] + lo[-1]) / 2))
                return cuts, thresholds
            at = low[failures[0]]
            if at <= start:
                return None
            j = np.searchsorted(low, at)
            k = np.searchsorted(knots, at)
            if not j or not k or not np.isfinite(lo[j - 1]):
                return None
            thresholds.append(float((hi[j - 1] + lo[j - 1]) / 2))
            start = float((at + knots[k - 1]) / 2)
            cuts.append(start)
        return None

    a, b = -1.0, 1.0
    for _ in range(38):
        mid = (a + b) / 2
        if feasible(mid) is None:
            b = mid
        else:
            a = mid
    cuts, thresholds = feasible(a)
    cuts = [round(x, 12) for x in cuts]
    thresholds = [round(x, 12) for x in thresholds]
    slack = np.inf
    for q, left, right in zip(thresholds, [-np.inf, *cuts], [*cuts, np.inf]):
        use = (low <= right) & (high >= left)
        slack = min(slack, float(pos[use].min() - q), float(q - neg[use].max()))
    assert slack >= a - 1e-9
    return {"cuts": cuts, "thresholds": thresholds, "empirical_min": slack}


if __name__ == "__main__":
    verify()
    model = json.loads((DATA / "models.json").read_text())["compact"]
    x, e, p = sample()
    low, high = ranges(x, model)
    outputs = []
    for t, dt in [
        (0.0095, 5e-9),
        (0.00952, 3e-10),
        (0.009527, 3e-10),
        (0.009528, 3e-10),
        (0.00953, 3e-10),
    ]:
        neg, pos = targets(e, p, t, dt)
        for groups in (2, 3) if t >= 0.009527 else (2,):
            item = dict(time=t, clock=dt, messages=groups, **plan(low, high, neg, pos, groups))
            outputs.append(item)
            print(item, flush=True)
    (DATA / "cuts.json").write_text(json.dumps(outputs, indent=2) + "\n")
