"""Check the code interpretation of the GS56 data using Python's standard library.

Read the saved anonymous groupings, then enumerate the degree-one affine
Cartesian code directly. Do not read prime values or the hidden row keys.
This is a reanalysis of the saved observations, not a new validation sample.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import csv

base = Path(__file__).resolve().parent / "gs56"


def rows(path):
    return [tuple(map(int, line.split())) for line in path.read_text().splitlines()]


def check_code(d):
    n = 1 << (d - 1)
    later = rows(base / "data" / f"later{d}.txt")
    assert len(later) == len(set(later)) == 3**d
    observed = set(later)
    grid = [tuple((x >> j) & 1 for j in range(d - 1)) for x in range(n)]
    # A constant and d-1 independent slopes. Each row of a map lists
    # the anonymous sources called 0, 1 and 2 at this grid point.
    for stage in ("first", "early"):
        groups = rows(base / "fitted" / f"{stage}{d}.map")
        assert len(groups) == n and all(len(g) == 3 for g in groups)
        assert sorted(i for g in groups for i in g) == list(range(3*n))
        predicted, weights = set(), Counter()
        for offset, *slopes in product(range(3), repeat=d):
            word = [(offset + sum(a*b for a,b in zip(slopes, x))) % 3 for x in grid]
            weights[sum(t != 0 for t in word)] += 1
            predicted.add(tuple(sorted(g[t] for g,t in zip(groups, word))))
        assert predicted == observed
        assert weights[0] == 1 and min(set(weights) - {0}) == n//2
    print(f"{d} factors, both maps. All {len(later):,} words agree. "
          f"Minimum distance {n//2} of {n} groups.")


def check_rectangle():
    with (base / "data" / "rectangle.csv").open() as f:
        entries = list(csv.DictReader(f))
    assert len(entries) == 27
    found = {tuple(int(r[k]) for k in ("a", "b", "c", "e")): int(r["prime"])
             for r in entries}
    assert set(found) == {(a,b,c,(b+c-a)%3) for a,b,c in product(range(3), repeat=3)}
    late = {k: p for k,p in found.items() if p > 300_000_000}
    assert late == {(2,0,1,2): 425_821_969}
    assert sum((a+c-b)%3 == e for a,b,c,e in found) == 9
    print("All 27 rectangle entries agree. The alternative sign fits exactly 9.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run Python with assertions enabled.")
    for factors in (5,6,7):
        check_code(factors)
    check_rectangle()
