"""Exact single-error diagnostic for a complete, anonymous first bank.

Inputs are binary records only. No angular order is available. Many alternative
copies of an imbalanced column can share the same clean context for a batched test.
"""

from collections import defaultdict

import numpy as np


def normal_pairs(x, table):
    """Mark pairs whose signs under the learned response are balanced."""
    assert np.all(x.sum(1) * 2 == x.shape[1])
    # Use joint counts. For two balanced binary tests the counts 00 and 11
    # agree, as do 01 and 10. The truth table comes from the trained network.
    u = x.astype(float)
    joint = u @ u.T
    count = (table[0] + table[3]) * joint + (table[1] + table[2]) * (x.shape[1] // 2 - joint)
    return count == x.shape[1] // 2


def partition_context(clean, orphan):
    """Rows sharing an intact response, and singleton rows with opposite signatures."""
    m, n = clean.shape
    buckets = defaultdict(list)
    for j, row in enumerate(np.packbits(clean.T, axis=1, bitorder="little")):
        buckets[int.from_bytes(row.tobytes(), "little")].append(j)
    inverse = (1 << m) - 1
    doubles = []
    opposites = []
    for key, members in buckets.items():
        assert len(members) == len(buckets[inverse ^ key])
        if len(members) == 2:
            doubles.append(members)
        elif len(members) == 1:
            if key < (inverse ^ key):
                opposites.append([members[0], buckets[inverse ^ key][0]])
        else:
            raise ValueError("Unexpected multiplicity")
    assert len(doubles) == 2 and 2 * len(opposites) + 4 == n
    return np.array(doubles), np.array(opposites), clean[orphan]


def diagnose(context, broken):
    """Return the one or two admissible repairs for each reported column."""
    doubles, singles, partner = context
    assert np.all(abs(broken.sum(1, dtype=np.int64) * 2 - broken.shape[1]) == 2)
    # A repeated complete signature forces the repair to separate its two rows.
    collision = broken[:, doubles[:, 0]] == broken[:, doubles[:, 1]]
    repeated = collision.any(1)
    assert (collision.sum(1) <= 1).all()
    # Otherwise one opposite pair has equal answers, identifying the two suspects.
    missing = broken[:, singles[:, 0]] == broken[:, singles[:, 1]]
    assert (missing.sum(1) == (~repeated)).all()
    candidates = np.where(
        repeated[:, None], doubles[collision.argmax(1)], singles[missing.argmax(1)]
    )
    signs = 2 * broken.astype(np.int32) - 1
    reverse = 2 * partner.astype(np.int32) - 1
    delta = (signs @ reverse)[:, None] - 2 * np.take_along_axis(
        signs, candidates, axis=1
    ) * reverse[candidates]
    admissible = delta == 0
    assert np.array_equal(admissible.sum(1), 1 + repeated.astype(int))
    return np.where(admissible, candidates, -1)


def one(view, table):
    """Single-record interface. Check the single-error premises before calling."""
    idx = np.flatnonzero(view.sum(1) * 2 != view.shape[1])
    if len(idx) != 1:
        raise ValueError("Expected one unbalanced question")
    clean = np.delete(view, idx, axis=0)
    orphan = np.flatnonzero(~normal_pairs(clean, table).any(1))
    if len(orphan) != 1:
        raise ValueError("Expected one unpaired question")
    at = diagnose(partition_context(clean, orphan[0]), view[idx])[0]
    return int(idx[0]), sorted(int(j) for j in at if j >= 0)


def exhaustive(x, table, rng):
    """Each experiment changes one cell. The evaluator alone knows the clean answer."""
    x = x.astype(np.uint8)
    m, n = x.shape
    lookup = normal_pairs(x, table)
    assert np.all(lookup.sum(1) == 1)
    identity = np.eye(n, dtype=np.uint8)
    totals = [0, 0]
    for i in range(m):
        keep = np.arange(m) != i
        intact = x[keep]
        # Only use relations between intact columns. Share this calculation
        # across the n separate histories with the same damaged question.
        orphan = np.flatnonzero(~lookup[keep][:, keep].any(1))
        assert len(orphan) == 1
        context = partition_context(intact, orphan[0])
        targets = rng.permutation(n)
        broken = x[i] ^ identity[targets]
        predictions = diagnose(context, broken)
        assert np.all((predictions == targets[:, None]).any(1))
        ambiguous = (predictions >= 0).all(1)
        # Verify that each second repair is an actual exchange of two state names.
        for j in np.flatnonzero(ambiguous):
            u, v = predictions[j]
            assert np.array_equal(intact[:, u], intact[:, v])
            assert x[i, u] != x[i, v]
            alternate = broken[j] ^ identity[u if targets[j] == v else v]
            assert np.array_equal(alternate, x[i] ^ identity[u] ^ identity[v])
        totals[0] += int((~ambiguous).sum())
        totals[1] += int(ambiguous.sum())
    return {"cells": m * n, "unique": totals[0], "two": totals[1], "misses": 0}
