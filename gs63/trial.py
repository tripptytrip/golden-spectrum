"""Check the graph bounds on the fixed rows and score the anonymous panel reader."""

import json, sys
from collections import Counter
from pathlib import Path
from itertools import combinations
from recognize import inspect, columns
from design import catalogue, special
from recover import axes
from observe import order


def bounds(top):
    c = columns(top)
    buckets = [[], [], []]
    left, right = set(special[:3]), set(special[3:])
    for i, j in combinations(range(401), 2):
        pair = {i, j}
        k = (
            2
            if pair & left and pair & right
            else 1 if pair <= left or pair <= right else 0
        )
        buckets[k].append(abs(397 - 2 * (c[i] ^ c[j]).bit_count()))
    print("Pair counts and extrema", [(len(t), min(t), max(t)) for t in buckets])
    assert max(buckets[0]) <= 39 and max(buckets[1]) <= 3
    assert min(buckets[2]) >= 197 and max(buckets[2]) <= 201
    keys = [tuple(((r >> j) ^ (r >> special[0])) & 1 for j in special) for r in top]
    count = sorted(Counter(keys).values())
    print("Class sizes", count)
    assert count == [98, 99, 100, 100]


def read(full):
    src = catalogue(Path("inputs"))
    bounds(src[0][:397])
    table = json.loads(Path("data/ladder.json").read_text())
    panels = table["panels"]
    labels = order(401, "target list", range(834))
    ref = table["reference"]
    # Test with every other target physically removed for the deepest panel.
    sample = panels[labels.index(833)]
    keep = ref + sample
    assert len(set(keep)) == 1201
    one = dict(
        reference=list(range(800)),
        answers=["".join(s[i] for i in keep) for s in table["answers"]],
    )
    masks, d, _ = axes(one)
    assert d == 401
    iso = inspect(masks[800:])
    assert iso[2:] == ((3, 5, 6, 7), (1, 2, 4, 8), 1)
    print("Single target with references alone", iso[2:])
    # The calibration uses the references. No membership lists are passed to axes.
    masks, d, _ = axes(dict(answers=table["answers"], reference=ref))
    assert d == 401
    cases = range(834) if full else [labels.index(e) for e in (0, 545, 832, 833)]
    answers = {}
    for t in cases:
        # A fresh ordering, whole row sign changes and a switch sign change.
        idx = order(d, "trial " + str(t), panels[t])
        rows = [
            masks[j] ^ (2**401 - 1 if i % 3 == 0 else 0) ^ (1 << (t % 401))
            for i, j in enumerate(idx)
        ]
        switches, singles, base, extra, g = inspect(rows)
        answers[t] = (switches, {idx[i] for i in singles}, base, extra, g)
    # The following comparison uses the key only for scoring.
    common = set.intersection(*map(set, panels))
    assert len(common) == 397 and set(sample) - common == {sample[i] for i in iso[1]}
    move = sum(1 << i for i in range(1, 401, 2))
    subset = [(1 << i) - 1 for i in range(d)] + [1 << i for i in range(1, d - 1)]
    true = order(
        d, "more groups", set(subset).union(*([x ^ move for x in p] for p in src))
    )

    # Compare full column strings, ignoring both signs and permutations.
    def canonical(rows):
        return columns(
            [
                x if x.bit_count() <= 200 else x ^ (2**401 - 1)
                for x in (r ^ rows[0] for r in rows)
            ]
        )

    lookup = {x: i for i, x in enumerate(canonical(true))}
    perm = [lookup[x] for x in canonical(masks)]
    assert sorted(perm) == list(range(d))
    totals = Counter()
    hits = []
    for t, (switches, singles, base, extra, g) in answers.items():
        e = labels[t]
        assert {perm[i] for i in switches[:3]} == set(special[:3])
        assert {perm[i] for i in switches[3:]} == set(special[3:])
        assert {true[i] ^ move for i in singles} == set(src[e][-4:])
        assert singles == set(panels[t]) - common
        assert extra == (1, 2, 4, 8) and g == 1
        totals[base] += 1
        if sum(base) == 21:
            hits.append(e)
    assert sorted(hits) == [545, 833]
    if full:
        assert len(totals) == 9
    print(
        "Recovered all seven switches and all four additions",
        len(cases),
        "of",
        len(cases),
    )
    print("Counts by fixed weights", sorted(totals.items()))
    print("Maximum weight depths", sorted(hits))


if __name__ == "__main__":
    read("--quick" not in sys.argv)
