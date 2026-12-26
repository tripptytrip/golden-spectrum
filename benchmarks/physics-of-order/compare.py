"""Three-way predictions, direct membership comparison, and one extra diameter."""

from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

import numpy as np

from physics import limits, order_score, projection, reduce, simulate

# isort: split
from evaluate import certificate, expected, keys
from geometry import examine, orientations, perfect, seam
from reader import Reader, expand, trained


@lru_cache(None)
def template(n):
    return [keys(z) for z in expected(n)]


def first_phase(z, n):
    # For each contiguous binary half, its two transitions differ by n/2.
    edges = z != np.roll(z, 1, axis=1)
    mask = edges.sum(1) == 2
    return np.flatnonzero(edges[mask, : n // 2].any(0)) if mask.any() else np.array([], int)


class Observer:
    def __init__(self):
        self.read = Reader().read
        self.gate = trained()

    def kind(self, z):
        # State codes 0 original, 1 incomplete, 2 complete with changed order.
        n = len(z)
        raw, level = self.read(self.gate, points=z)
        b = level == 0
        if len(raw) == 0:
            raise ArithmeticError("unresolved projection tie")
        if b.sum() != n // 2:
            return 1, None
        bank = expand(raw, n)
        if keys(bank[b]) == template(n)[0]:
            return 0, None
        cycle = certificate(bank, level, template(n))
        assert cycle is not None
        return 2, (cycle, first_phase(bank[b], n))


def same_order(c, p):
    return np.all(np.isin(np.diff(p.argsort()[np.r_[c, c[0]]]) % len(c), [1, len(c) - 1]))


def predict_boundary(raw, n, shift):
    # Return the two state IDs to query. Only the nearer bracketing diameter is used.
    J = raw[2:6].reshape(2, 2)
    u, _s, vh = np.linalg.svd(J)
    angle = np.arctan2(vh[0, 1], vh[0, 0])
    edge = (angle - np.pi / 2) * n / (2 * np.pi) - shift
    i = int(np.ceil(edge))
    k = i - 1 if edge < i - 0.5 else i
    return i, k, u[:, 0]


def decide(i, k, n, seen):
    return (i + int(k == i and seen < 0) - int(k < i and seen > 0)) % (n // 2)


def guesses(raw, n, shift, a):
    i, k, axis = predict_boundary(raw, n, shift)
    trace = int(np.ceil((a - np.pi / 2) * n / (2 * np.pi) - shift)) % (n // 2)
    return trace, i, k, axis


def test(item, observer):
    meta, raw, cloud = item
    r = meta["radius"]
    shift = meta["offset"]
    n = len(cloud)
    m = n // 2
    a, mag, err, fast, s = reduce(raw)
    bend = mag * r
    lo, hi = limits(a, n, shift)
    theta = 2 * np.pi * (np.arange(n) + shift) / n
    x = np.cos(theta)
    y = np.sin(theta)
    A, B, C, D = raw[6:] * r * 0.5
    # Row orthonormalisation is an invertible change of output coordinates.
    # Drop the constant term and apply it before evaluating this very thin image.
    coeff = np.array([[1.0, 0.0, (D - B) / 2, -C], [0.0, 1.0, (A - C) / 2, B]])
    basis = np.stack([x, y, np.cos(2 * theta), np.sin(2 * theta)])
    quadratic = (np.linalg.svd(coeff, full_matrices=False)[2] @ basis).T
    xx = np.cos(theta - a)
    model = np.column_stack([xx, (np.sin(theta - a) + bend * 0.5 * xx * xx) / max(1.0, bend * 0.5)])
    # Finish all forecasts before using the physical state cloud.
    simple, sinfo = observer.kind(model)
    full, finfo = observer.kind(quadratic)
    rho = order_score(raw[6:], r, n, shift)
    assert (rho < 1) == (full == 0), (rho, full)
    projected = projection(a, n, shift)
    if bend < lo:
        assert simple == 0
    if bend > hi:
        assert simple == 2 and same_order(sinfo[0], projected), (meta, bend, hi)
    trace, i, k, axis = guesses(raw, n, shift, a)
    # Only these two rows are used for the optional refinement.
    first = cloud[k % n]
    second = cloud[(k + m) % n]
    single = decide(i, k, n, axis @ (first - raw[:2]))
    double = decide(i, k, n, axis @ (first - second))
    # Evaluation.
    actual, info = observer.kind(cloud)
    row = {
        **meta,
        "stretch": s,
        "bend": bend,
        "quadratic_score": rho,
        "relative_residual": err,
        "lower": lo,
        "upper": hi,
        "threshold": 0 if bend < lo else 2 if bend > hi else 1,
        "shear": simple,
        "second": full,
        "actual": actual,
        "wrong_order_match": 0,
        "second_order_match": 0,
        "projection_match": 0,
        "arc": 0,
        "perfect": 0,
        "first_count": -1,
        "survivor": -1,
        "trace_phase": trace,
        "linear_phase": i % m,
        "test_index": k % n,
        "single_phase": single,
        "pair_phase": double,
        "pair_gap": abs(axis @ (first - second)),
        "boundary_distance": abs(((fast - np.pi / 2) * n / (2 * np.pi) - shift) - k),
    }
    if actual == 2:
        c, phases = info
        cut = seam(c)
        possible = [] if cut is None else [examine(o) for o in orientations(c.tolist(), cut[0])]
        row.update(
            wrong_order_match=int(simple == 2 and same_order(c, sinfo[0])),
            second_order_match=int(full == 2 and same_order(c, finfo[0])),
            projection_match=int(same_order(c, projected)),
            arc=int(any(p.applies for p in possible)),
            perfect=int(any(perfect(p.order) for p in possible)),
            first_count=len(phases),
            survivor=int(phases[0]) if len(phases) == 1 else -1,
        )
    return row


def records(name, raw, cloud, rr, offset, observer, jobs):
    n = cloud.shape[-2]

    def items():
        for i, block in enumerate(cloud):
            for j, r in enumerate(rr):
                for h, time in enumerate(simulate.STOPS):
                    yield (
                        {
                            "sample": name,
                            "centre": i,
                            "radius": r,
                            "periods": time,
                            "n": n,
                            "offset": offset,
                        },
                        raw[i, h],
                        block[j, h],
                    )

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        return list(pool.map(lambda item: test(item, observer), items()))


def report(rows):
    t = {k: np.array([r[k] for r in rows]) for k in rows[0]}
    who = t["actual"]
    bad = who == 2
    S = t["survivor"]
    stats = {"total": len(rows), "actual": np.bincount(who, minlength=3).tolist()}
    for key in ["threshold", "shear", "second"]:
        mat = np.bincount(3 * t[key] + who, minlength=9).reshape(3, 3)
        stats[key] = mat.tolist()
    for key in ["arc", "perfect", "wrong_order_match", "second_order_match", "projection_match"]:
        stats[key] = int(t[key].sum())
    stats["unique_half"] = int((S >= 0).sum())
    for key in ["trace_phase", "linear_phase", "single_phase", "pair_phase"]:
        stats[key] = int((t[key] == S).sum())
    stats["fixed"] = int((bad & (t["linear_phase"] != S) & (t["pair_phase"] == S)).sum())
    stats["spoiled"] = int((bad & (t["linear_phase"] == S) & (t["pair_phase"] != S)).sum())
    stats["queries_if_shear_wrong"] = int((t["shear"] == 2).sum())
    stats["selected_wrong_and_correct_half"] = int(
        (bad & (t["shear"] == 2) & (S == t["pair_phase"])).sum()
    )
    return stats
