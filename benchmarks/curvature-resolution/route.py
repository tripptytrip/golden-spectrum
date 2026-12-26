"""Try one cross-layer match from an anonymous complete hierarchy plus references."""

from concurrent.futures import ThreadPoolExecutor

import numpy as np

from source import physics

# isort: split
from compare import certificate, expand, template
from observe import propose

from probes import square
from survival import brute, components


def selector(points, order, a, identify, side):
    """The only references available here are the two callbacks."""
    n = len(order)
    m = n // 2
    h = m // 2
    ids = ((round(a) + np.array([[-1, 1, -3, 3]]) * (n // 8) + np.arange(2)[:, None]) % n).ravel()
    rows = identify(ids)
    ranks = order.argsort()[rows]
    if any(np.ptp((ranks + j * ids) % n) == 0 for j in [1, -1]):
        return "compatible", -1, -1, -1, 0
    # Fill only the eight requested slots. All unobserved coordinates stay NaN.
    z = np.full_like(points, np.nan)
    z[ids] = points[rows]
    positive, phase = square(z, a, 8)
    if positive != 1:
        return "negative", -1, -1, -1, 0
    gap = int(propose(points, order)[1])
    baseline = (gap + h) % m
    variants = (np.arange(n)[:, None] - np.arange(m)) % n < m
    claimed = (ids - phase) % m < h
    residual = variants[ranks] ^ claimed[:, None]
    keep = np.flatnonzero(np.all(residual == residual[:1], axis=0))
    count = len(keep)
    while len(keep) > 1:
        alternatives = variants[:, keep] ^ residual[:1, keep]
        j = int(np.argmin(abs(2 * alternatives.sum(1) - len(keep))))
        answer = side(order[j], phase)
        keep = keep[alternatives[j] == answer]
    if not len(keep):
        return "conflict", phase, -1, baseline, 0
    return "offer", phase, int(keep[0]), baseline, count


def evaluate(obs, item):
    meta, cloud, angle, labels = item
    z = cloud[labels]
    n = len(z)
    m = n // 2
    h = m // 2
    raw, layer = obs.read(obs.gate, points=z)
    assert len(raw)
    if np.sum(layer == 0) != m:
        return dict(
            meta,
            actual=1,
            result="incomplete",
            truth=-1,
            correct=-1,
            baseline=-1,
            guesses=0,
            extra=0,
            phase=-1,
            proposed=-1,
        )
    order = certificate(expand(raw, n), layer, template(n))
    assert order is not None
    asked = set()

    def identify(ids):
        assert len(set(ids)) == 8
        asked.update(labels.argsort()[ids])
        return labels.argsort()[ids]

    def side(row, phase):
        assert row not in asked
        asked.add(row)
        return (labels[row] - phase) % m < h

    status, q, b, old, num = selector(z, order, angle, identify, side)
    # Unblind only after choosing the match, keeping rotation and reversal fixed.
    c = labels[order]
    step = (c - np.roll(c, 1)) % n
    typ = 0 if (step == 1).all() or (step == n - 1).all() else 2
    correct_pairs = (
        {(w, v) for size, w, target, v in brute(c) if size == m and target == h}
        if typ == 2
        else set()
    )
    return dict(
        meta,
        actual=typ,
        result=status,
        truth=len(correct_pairs),
        correct=int((b, q) in correct_pairs),
        baseline=int((old, q) in correct_pairs),
        guesses=num,
        extra=len(asked) - 8,
        phase=q,
        proposed=b,
    )


def route_rows(obs, name, raw, rr, y, jobs):
    rng = np.random.default_rng(26001235)

    def items():
        for n in [128, 256, 512]:
            for i, k, t in np.ndindex(y.shape[:3]):
                meta = {
                    "panel": name,
                    "n": n,
                    "centre": i,
                    "radius": rr[k],
                    "periods": physics.simulate.STOPS[t],
                }
                yield (
                    meta,
                    y[i, k, t, :: 512 // n],
                    components(raw[i, t], rr[k], n)[0],
                    rng.permutation(n),
                )

    with ThreadPoolExecutor(jobs) as pool:
        return list(pool.map(lambda e: evaluate(obs, e), items()))
