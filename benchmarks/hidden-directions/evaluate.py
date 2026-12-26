"""The answer key lives on this side of the experiment only."""

import numpy as np

from reader import expand


def expected(n):
    # Definition of the square-wave families from the preceding study.
    period = n
    result = []
    while period % 2 == 0:
        result.append(
            (np.arange(n)[None, :] - np.arange(period // 2)[:, None]) % period < period // 2
        )
        period //= 2
    return result


def keys(x):
    b = np.packbits(x ^ x[:, :1], axis=1)
    return set(map(bytes, b))


def score(matrix, stage, true):
    k = len(true)
    hits = [len(keys(matrix[stage == i]) & truth) for i, truth in enumerate(true)]
    sizes = np.bincount(stage, minlength=k)
    exact = [int(len(truth) == hit == count) for truth, hit, count in zip(true, hits, sizes)]
    return [
        int(all(exact) and len(sizes) == k),
        len(matrix),
        int(sizes[0]),
        sum(hits),
        *exact,
        *hits,
    ]


def catalogue(directory):
    a = np.load(directory / "answer.npz")
    p = np.load(directory / "guesses.npz")
    order = np.argsort(a["location"])
    offsets, idx, cuts = p["offset"], p["stage"], p["cuts"]
    names = a["keys"]
    n = names.shape[1]
    truth = [keys(z) for z in expected(n)]
    data = np.load(directory / "views.npy", mmap_mode="r")
    groups = ["early", "sitnikov", "figure", "unpaired"]
    if len(a["counts"]) == 1:
        groups = ["fresh"]
    result = []
    for q, k in enumerate(order):
        use = slice(offsets[k], offsets[k + 1])
        anonymous = expand(cuts[use], n)
        stage = idx[use]
        cycle = certificate(anonymous, stage, truth)
        # A direct baseline that knows to seek an angular order.
        points = data[k] - data[k].mean(0)
        direct = np.argsort(np.arctan2(points[:, 1], points[:, 0]))
        polar = adjacencies(names[q, direct])
        matched = adjacencies(names[q, cycle]) if cycle is not None else -1
        x = anonymous[:, np.argsort(names[q])]
        first = x[stage == 0]
        opposite = (
            np.all(first[:, : n // 2] != first[:, n // 2 :], axis=0)
            if len(first)
            else np.zeros(n // 2, dtype=bool)
        )
        polar_overlap = adjacencies(direct.argsort()[cycle]) if cycle is not None else -1
        result.append(
            score(x, stage, truth)
            + [opposite.sum(), int(opposite[0]), polar_overlap, matched, polar]
        )
    return groups, np.split(np.array(result), np.cumsum(a["counts"])[:-1]), p, a


def adjacencies(labels):
    d = (labels - np.roll(labels, 1)) % len(labels)
    return int(np.sum((d == 1) | (d == len(labels) - 1)))


def certificate(x, stage, truth):
    """A test for isomorphism, used only after the discoveries have been frozen."""
    n = x.shape[1]
    if list(np.bincount(stage)) != list(map(len, truth)):
        return None
    first = x[stage == 0]
    da = (first != first[:, :1]).sum(0)
    nb = np.flatnonzero(da == 1)
    if len(nb) != 2:
        return None
    db = (first != first[:, [nb[0]]]).sum(0)
    pos = np.where(db < da, da, -da) % n
    if len(np.unique(pos)) != n:
        return None
    order = pos.argsort()
    if score(x[:, order], stage, truth)[0]:
        return order
    return None


def paired(a, p):
    cuts, stage, offset = p["cuts"], p["stage"], p["offset"]
    order = a["location"].argsort()
    identity = a["keys"]
    return lambda q: (
        expand(cuts[offset[order[q]] : offset[order[q] + 1]], identity.shape[1])[
            :, np.argsort(identity[q])
        ],
        stage[offset[order[q]] : offset[order[q] + 1]],
    )


def structure(result):
    good = result[:, 0] == 1
    layers = len(expected(512))
    cert = result[:, -2] >= 0
    false = cert & ~good
    assert np.array_equal(good, result[:, -2] == 512)
    assert np.array_equal(cert, result[:, 2] == 256)
    assert np.all(result[good, -5] == 256)
    wrong = result[false]

    def frequencies(field):
        return {str(k): int(v) for k, v in zip(*np.unique(field, return_counts=True))}

    return {
        "total": len(result),
        "exact": good.sum(),
        "right_size": (result[:, 1] == 511).sum(),
        "canonical": cert.sum(),
        "misleading": false.sum(),
        "false_correct_totals": frequencies(wrong[:, 3]),
        "false_first_hits": frequencies(wrong[:, 4 + layers]),
        "false_common_opposites": frequencies(wrong[:, -5]),
        "false_accepting_height_pair": wrong[:, -4].sum(),
        "false_accepting_polar": (wrong[:, -3] == 512).sum(),
        "layers": result[:, 4 : 4 + layers].sum(0),
        "mean_hits": result[:, 3].mean(),
        "direct": (result[:, -1] == 512).sum(),
        "direct_and_exact": (good & (result[:, -1] == 512)).sum(),
        "false_neighbours": np.quantile(result[false, -2], [0, 0.5, 1]) if false.any() else [],
        "polar_exact_when_misleading": int(np.sum((result[:, -1] == 512) & false)),
    }


def agreement(sit, lookup):
    ok = (sit[:, -2] >= 0).reshape(-1, 4)
    solved = sit[:, 0].reshape(-1, 4)
    statistics = []
    for h in range(3):
        both = ok[:, h] & ok[:, h + 1]
        same = both.copy()
        for j in np.flatnonzero(both):
            first = []
            for i in [h, h + 1]:
                m, st = lookup(576 + 4 * j + i)
                first.append(keys(m[st == 0]))
            # Equal first banks give identical later banks under the shared symmetric gate.
            same[j] = first[0] == first[1]
        assert np.all(solved[same, h] == solved[same, h + 1])
        wrong = np.flatnonzero(same & (solved[:, h] == 0))
        statistics.append(
            {
                "false_ids": wrong,
                "pairs": len(ok),
                "earlier_passes": ok[:, h].sum(),
                "earlier_false": (ok[:, h] & ~solved[:, h].astype(bool)).sum(),
                "both": both.sum(),
                "agree": same.sum(),
                "both_false": (both & (solved[:, h] == 0) & (solved[:, h + 1] == 0)).sum(),
                "wrong_after_agreement": (same & (solved[:, h] == 0)).sum(),
                "correct_retained": (same & (solved[:, h] == 1)).sum(),
            }
        )
    return statistics


def all_anchors(group, lookup, start):
    """Surviving false identifications by which side information is supplied."""
    truth = expected(512)[0]
    index = {next(iter(keys(v[None, :]))): j for j, v in enumerate(truth)}
    opposite = np.zeros(256, dtype=int)
    cuts = np.zeros(256, dtype=int)
    for i in np.flatnonzero((group[:, 0] == 0) & (group[:, -2] >= 0)):
        x, st = lookup(i + start)
        first = x[st == 0]
        opposite += np.all(first[:, :256] != first[:, 256:], axis=0)
        for col in keys(first).intersection(index):
            cuts[index[col]] += 1
    assert opposite[0] == np.sum(group[(group[:, 0] == 0) & (group[:, -2] >= 0), -4])
    return {"opposite": opposite, "cut": cuts}
