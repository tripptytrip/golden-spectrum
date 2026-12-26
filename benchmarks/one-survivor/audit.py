"""Verify the finite theorem hypotheses and compare with direct partition matching."""

import argparse
import csv
import itertools
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

from geometry import examine, orient, orientations, perfect, predict, widths

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def canon(v):
    # Complementary output vectors name the same question.
    return v if not v[0] else v.translate(SWAP)


SWAP = bytes.maketrans(bytes([0, 1]), bytes([1, 0]))


@lru_cache(None)
def catalogue(n):
    return {
        canon(bytes((j - b) % (2 * w) < w for j in range(n))): (w, b)
        for w in widths(n)
        for b in range(w)
    }


def direct(c):
    """Independent brute check. Compare each binary partition to every possible depth."""
    n = len(c)
    masks = catalogue(n)
    assert len(masks) == n - 1
    position = [0] * n
    for i, label in enumerate(c):
        position[label] = i
    matches = set()
    for v, (w, b) in masks.items():
        observed = canon(bytes([v[j] for j in position]))
        if observed in masks:
            matches.add((w, b, *masks[observed]))
    return matches


def same(matches):
    return [x for x in matches if x[0] == x[2]]


def tested(a):
    matches, extra = predict(a)
    actual = direct(a.order)
    assert matches == actual, (a.order, actual, matches)
    assert len(same(actual)) == 1 and len(actual) <= len(widths(len(a.rank))) + 1
    if a.reach == len(a.order) - 1:
        assert perfect(a.order) == (len(matches) == len(widths(len(a.rank))) + 1)
    return matches, extra


def previous():
    rows = []
    for name in ["views", "fresh"]:
        with (ROOT.parent / "hidden-directions" / "data" / f"{name}.csv").open() as f:
            for r in csv.DictReader(f):
                if 0 <= int(r["cycle_true_edges"]) < 512:
                    rows.append(r)
    return rows


def finite():
    old = previous()
    with (DATA / "orders.csv").open() as f:
        orders = list(csv.DictReader(f))
    assert len(orders) == len(old) == 473
    fields = ["view", "centre", "radius", "periods"]
    header = [
        *fields,
        "opening",
        "direction",
        "prefix",
        "max_jump",
        "triple_end",
        "unused",
        "opposite_crossings",
        "perfect",
        "true_start",
        "all_shared",
        "matches",
        "spacing_widths",
    ]
    table = [header]
    W = widths(512)
    matrix = [[0 for _ in W] for _ in W]
    counts = Counter()
    profile = Counter()
    subgroups = {}
    union = set()
    for row, r in zip(orders, old, strict=True):
        ids = [r[k] for k in fields]
        assert ids == [row[k] for k in fields]
        c = list(map(int, row["cycle"].split()))
        assert sorted(c) == list(range(512)) and c[0] == 0 and c[1] < c[-1]
        union.add(tuple(c))
        assert sum((u - c[i - 1]) % 512 in [1, 511] for i, u in enumerate(c)) == int(
            r["cycle_true_edges"]
        )
        k, cross, a = orient(c)
        hits, fallback = tested(a)
        assert cross.count(0) == 1 and cross[(k + 256) % 512] == 2
        assert max(abs(a.rank[j - 1] - v) for j, v in enumerate(a.rank)) <= 15
        assert len(same(hits)) == int(r["matching"]) == int(r["hits1"]) == 1
        assert perfect(a.order) == (len(hits) == 10)
        for w, b, v, d in hits:
            matrix[W.index(w)][W.index(v)] += 1
        profile[a.reach] += 1
        subgroup = subgroups.setdefault(ids[0], Counter())
        subgroup[len(hits)] += 1
        counts[len(hits)] += 1
        direction = 1 if a.order[0] == c[k] else -1
        record = [
            a.order[0],
            direction,
            a.reach,
            a.limit,
            a.triple,
            k,
            cross[(k + 256) % 512],
            int(perfect(a.order)),
            same(hits)[0][3],
            len(hits),
            " ".join("/".join(map(str, q)) for q in sorted(hits, key=lambda q: (-q[0], q[1]))),
            " ".join(map(str, fallback)),
        ]
        table.append(ids + list(map(str, record)))
    return table, {
        "views": len(old),
        "distinct_cycles": len(union),
        "same_layer_one": sum(counts.values()),
        "first_connected_prefix": dict(sorted(profile.items())),
        "unrestricted": dict(sorted(counts.items())),
        "by_sample": {k: dict(sorted(v.items())) for k, v in subgroups.items()},
        "width_order": W,
        "reconstructed_by_true": matrix,
    }


def one_small(c):
    """Try every opening and orientation until the theorem applies."""
    for k in range(len(c)):
        for y in orientations(c, k):
            a = examine(y)
            if a.applies:
                return a
    return None


def all8():
    counts = Counter()
    hit = Counter()
    example = {}
    for tail in itertools.permutations(range(1, 8)):
        if tail[0] > tail[-1]:
            continue
        c = [0, *tail]
        a = one_small(c)
        common = len(same(direct(c)))
        counts[common] += 1
        example.setdefault(common, c)
        if a:
            matches, _ = tested(a)
            assert common == 1
            hit[len(matches)] += 1
    assert sum(counts.values()) == 2520
    return {
        "total": sum(counts.values()),
        "same_layers": dict(sorted(counts.items())),
        "applies": sum(hit.values()),
        "unrestricted_when_applies": dict(sorted(hit.items())),
        "examples": example,
    }


def all16():
    # Every way to expand an arc on each step after its first state, up to rotation
    # of the original labels. The last state is forced.
    counts = Counter()
    hit = Counter()
    outside = Counter()
    for actions in itertools.product([0, 1], repeat=14):
        lo = hi = 0
        c = [0]
        for left in actions:
            if left:
                lo -= 1
            else:
                hi += 1
            c.append((lo if left else hi) % 16)
        c.append(hi + 1)
        a = examine(c)
        if a.applies:
            matches, _ = tested(a)
            hit[len(matches)] += 1
        else:
            matches = direct(c)
            outside[len(same(matches))] += 1
        counts[len(same(matches))] += 1
    assert sum(counts.values()) == 16384
    return {
        "total": sum(counts.values()),
        "same_layers": dict(sorted(counts.items())),
        "applies_in_given_orientation": sum(hit.values()),
        "unrestricted_when_applies": dict(sorted(hit.items())),
        "outside": dict(sorted(outside.items())),
    }


def run(write):
    rows, report = finite()
    report["cycles8"] = all8()
    report["growth16"] = all16()
    csv_path = DATA / "certificates.csv"
    output = DATA / "summary.json"
    text = json.dumps(report, indent=2) + "\n"
    if write:
        with csv_path.open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
        output.write_text(text)
    else:
        with csv_path.open() as f:
            assert rows == list(csv.reader(f))
        assert json.loads(text) == json.loads(output.read_text())
    print("All", report["views"], "cases have one common question at the same depth.")
    print("Counts allowing depth changes", report["unrestricted"])
    print("8-state cycles checked", report["cycles8"]["total"])
    print("16-state growing orders checked", report["growth16"]["total"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--write", action="store_true", help="Update the checked certificates and summary"
    )
    if not __debug__:
        p.error("Enable assertions")
    run(p.parse_args().write)
