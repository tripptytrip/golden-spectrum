"""Recheck the old constructions and certify the nine-by-834 array.
All construction checks in this file use integers and Python's standard library.
"""

from collections import Counter
from math import gcd
import json
from pathlib import Path
from corners64 import legal, missing, profile, relation, seven, weights
from design import picks, special, construction, frame, lower
from certificate import cofactor, corner, z, weights as residual_weights

root = Path("inputs")
I = special[:4]


def dot(k, d):
    return sum(x * y for x, y in zip(k, d, strict=True))


def key(d):
    return tuple(d[j] for j in I)


def load(e):
    return json.loads((root / f"witness{e}.json").read_text())["digits"]


def old_cofactors():
    # Rebuild the GS60 orientation and check the primitive scale as in GS61.
    spec = json.loads((root / "witness831.json").read_text())
    raw = frame(dict(permutation=spec["permutation"], row_flips=[], column_flips=[]))
    mask = (1 << 396) - 1
    rows = []
    for x in [mask] + [(row ^ raw[0]) & mask for row in raw[1:]]:
        rows.append(x + (int(sum((x >> j) & 1 for j in picks) >= 2) << 396))
    k = list(map(int, (root / "cofactors831.txt").read_text().split()))
    assert len(k) == 397 and gcd(*k) == 1 and sum(k) == 0
    piv = {}
    for r in rows:
        assert sum(a for j, a in enumerate(k) if (r >> j) & 1) == 0
        while r:
            pivot = r & -r
            if pivot not in piv:
                piv[pivot] = r
                break
            r ^= piv[pivot]
    assert len(piv) == 396 and 3 * (abs(k[-1]) << 395) > 396**198
    assert dot(k, spec["digits"]) == 3**831
    return k


def ordering(k, e, choices):
    a, b, c, v = [k[i] for i in I]
    assert v < 0
    err = [2 * x + v for x in (a, b, c)]
    # Difference between any two errors is bounded by 15 times their l1 norm.
    width = 15 * sum(map(abs, err))
    assert width < -v

    def score(q):
        return dot(q, (a, b, c, v))

    order = sorted(choices, key=score, reverse=True)
    for q in order:
        assert 2 * score(q) == -v * missing(q) + dot(q[:3], err)
    assert all(missing(x) >= missing(y) for x, y in zip(order, order[1:]))
    assert all(missing(q) == 18 and profile(q) == (3, 5, 6, 7) for q in order[:24])
    assert missing(order[24]) == 17
    own = key(load(e))
    assert len({score(q) for q in order}) == 912
    print(
        "Depth",
        e,
        "width in millionths",
        width * 10**6 // (-v),
        "score rank",
        1 + order.index(own),
        "of",
        len(order),
    )
    print(
        "Top 24 as millionths of target",
        score(order[23]) * 10**6 // 3**e,
        "to",
        score(order[0]) * 10**6 // 3**e,
        "next",
        score(order[24]) * 10**6 // 3**e,
    )


def earlier(choices, k):
    counts = Counter()
    hits = []
    for e, d in enumerate(
        [
            [int(x, 16) for x in line]
            for line in (root / "digits.txt").read_text().splitlines()
        ]
        + [load(832), load(833)]
    ):
        assert dot(k, d) == 3 ** e and key(d) in choices
        counts[profile(key(d))] += 1
        if abs(sum(relation(key(d)))) == 21:
            hits.append(e)
    assert hits == [545, 833] and sum(counts.values()) == 834
    print("Original GS62 counts", sorted(counts.items()))
    for e, d in [
        (545, [int(x, 16) for x in (root / "digits.txt").read_text().splitlines()[545]])
    ] + [(e, load(e)) for e in (831, 832, 833)]:
        q = key(d)
        print(
            "Example",
            e,
            "seven",
            seven(q),
            "missing",
            missing(q),
            "signed",
            relation(q),
        )
    old = json.loads((root / "other832.json").read_text())
    assert len(old) == 8 and all(key(d["digits"]) in choices for d in old)
    print(
        "Other eight 832 corner profiles",
        sorted(Counter(profile(key(d["digits"])) for d in old).items()),
    )


def verify():
    choices = set(legal())
    assert len(choices) == 912
    k = list(map(int, (root / "cofactors.txt").read_text().split()))
    top = construction(root, 833)[:396]
    cofactor(top, k)
    assert all(sum(a for j, a in enumerate(k) if (r >> j) & 1) == 0 for r in top)
    ordering(old_cofactors(), 831, choices)
    ordering(k, 833, choices)
    earlier(choices, k)
    observed = set()
    extras = set()
    for i in range(9):
        lines = (root / f"panel{i}.txt").read_text().splitlines()
        assert len(lines) == 834
        q = key([int(x, 16) for x in lines[0]])
        assert q in choices
        protected = None
        for e, line in enumerate(lines):
            assert len(line) == 397
            d = [int(x, 16) for x in line]
            assert key(d) == q and dot(k, d) == 3**e
            rows = lower(d)
            assert len(rows) == 4
            extras.update(rows)
            block = tuple(corner(r) for r in rows)
            if protected is None:
                protected = block
            assert block == protected
            w = residual_weights([z(*r) for r in block])
            assert w == weights(q) and w in ((1, 2, 4, 8), (-1, -2, -4, -8))
        observed.add(profile(q))
        print(
            "Series",
            i,
            "seven",
            seven(q),
            "missing",
            missing(q),
            "signed",
            relation(q),
            "depths",
            len(lines),
        )
    assert len(observed) == 9 and observed == {profile(q) for q in choices}
    assert len(extras) == 4 * 9 * 834 and extras.isdisjoint([0] + top)
    print("All 7506 witnesses verified. Different additions", len(extras))


if __name__ == "__main__":
    verify()
