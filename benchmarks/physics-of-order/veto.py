"""A necessary test on two selected state identities. No true ranks go to the reader."""

from concurrent.futures import ThreadPoolExecutor

import numpy as np

from physics import cubic, sample, simulate

# isort: split
from observe import contiguous, propose
from reader import expand
from rebuild import recover

from compare import predict_boundary


def guard(points, observer, labels, weak):
    # The input is row-shuffled. labels are reserved for returning the two requested
    # identities, then for evaluation after the candidate half has been chosen.
    n = len(points)
    m = n // 2
    raw, level = observer.read(observer.gate, points=points)
    assert len(raw) > 0
    if (level == 0).sum() != m:
        return [1] + [-1] * 6
    cycle = np.array(recover(expand(raw[level == 0], n)))
    candidate = propose(points, cycle)[0]["local"]
    marked = np.zeros(n, dtype=bool)
    marked[candidate] = True

    def passes(k):
        u, v = (np.flatnonzero(labels == j % n).item() for j in (k, k + m))
        return int(marked[u] != marked[v])

    fixed = passes(0)
    weak_check = passes(weak)
    # Only the evaluator below uses the full assignment of row identities.
    c = labels[cycle]
    d = (np.roll(c, 1) - c) % n
    correct = np.all((d == 1) | (d == n - 1))
    ok = contiguous(labels[candidate], n)
    shifts = expand(raw[level == 0], n)[:, labels.argsort()]
    all_valid = np.count_nonzero((shifts != np.roll(shifts, 1, axis=1)).sum(1) == 2)
    v = marked[labels.argsort()]
    total = np.count_nonzero(v[:m] != v[m:])
    assert not ok or (fixed and weak_check and total == m)
    return [0 if correct else 2, int(ok), fixed, weak_check, total, all_valid, int(weak % m)]


def veto_rows(tag, raw, y, rr, observer, jobs):
    rng = np.random.default_rng(112802)
    n = y.shape[-2]

    def cases():
        for i, k, h in np.ndindex(y.shape[:3]):
            q = y[i, k, h]
            order = rng.permutation(n)
            j = predict_boundary(raw[i, h], n, 0.0)[1]
            yield [tag, i, rr[k], simulate.STOPS[h], n], q[order], order, j

    def run(item):
        meta, points, order, j = item
        return meta + guard(points, observer, order, j)

    with ThreadPoolExecutor(jobs) as pool:
        return list(pool.map(run, cases()))


def summarize(rows):
    a = np.array([r[5:] for r in rows])
    any_wrong = a[:, 0] == 2
    invalid = a[:, 1] == 0
    keep = a[:, 1] == 1
    return {
        "total": len(rows),
        "original": int((a[:, 0] == 0).sum()),
        "incomplete": int((a[:, 0] == 1).sum()),
        "wrong_complete": int(any_wrong.sum()),
        "valid_selected": int(keep.sum()),
        "without_first": int((a[:, 5] == 0).sum()),
        "invalid_selected": int(invalid.sum()),
        "slip_height": int((invalid & (a[:, 2] == 1)).sum()),
        "slip_weak": int((invalid & (a[:, 3] == 1)).sum()),
        "slip_both": int((invalid & (a[:, 2] == 1) & (a[:, 3] == 1)).sum()),
        "wrong_but_valid_half": int((keep & any_wrong).sum()),
    }


def independent(jobs):
    g = sample(26001230, 128)
    g[:, 0] *= 0.55 / 0.35
    rr = np.array([0.02, 0.05, 0.1])
    return cubic(g, jobs=jobs), simulate.sitnikov(4096, 256, jobs, grid=g, radii=rr)[3], rr


HEADER = [
    "sample",
    "centre",
    "radius",
    "periods",
    "n",
    "actual",
    "true_half",
    "fixed_pass",
    "weak_pass",
    "opposites_split",
    "valid_halves",
    "weak_id",
]
