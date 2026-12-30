"""Independent finite checks of the published examples. Python 3.10+, no packages."""

import json
from functools import cache
from itertools import combinations
from math import isclose, isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OFFSETS = [i for i in range(-48, 49, 2) if i]
SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31)


def read(study, filename):
    return json.loads((ROOT / ("prime-" + study) / "evidence" / (filename + ".json")).read_text())


@cache
def prime(n):
    if n < 2 or n % 2 == 0:
        return n == 2
    return all(n % d for d in range(3, isqrt(n) + 1, 2))


def same_clues(starts):
    """Return positions surviving the divisibility screen for each group."""
    assert all(prime(p) and prime(p + 42) for p in starts)
    readings = {tuple(j for j in OFFSETS if all((p + j) % d for d in SMALL)) for p in starts}
    assert len(readings) == 1
    return [j for j in readings.pop() if 0 < j < 42]


def directions():
    assert prime(449) and prime(457) and 441 % 7 == 455 % 7 == 0
    assert all(not prime(n) for n in range(450, 457))
    data = read("return", "confirmation")
    for ring, gap, sign in (("3", "6", -1), ("5", "8", 1)):
        intervals = set()
        for block in ("initial", "confirmation"):
            table = data[block]["tables"][ring]
            values = table["adjusted_observations_by_range"]
            intervals.update(values)
            assert all(sign * v > 0 for v in values.values())
            cell = table["pool"]["bins"][gap]
            assert isclose(cell["left"] - cell["right"], cell["observed"])
            assert sign * cell["observed"] > 0 and sign * cell["forecast"] > 0
            raw = cell["in_hits"] / cell["incoming"] - cell["out_hits"] / cell["outgoing"]
            assert sign * raw < 0
        assert len(intervals) == 8
    print("240   Both adjusted signs hold in all eight ranges. The raw pooled signs reverse.")


def selection():
    pair = read("selection", "challenge")["example"]
    assert same_clues(pair["centres"]) == [4, 10, 22, 24, 30, 34]
    rows = [[j for j in OFFSETS if prime(p + j)] for p in pair["centres"]]
    assert rows == pair["prime_offsets"]
    assert [[j for j in row if 0 < j < 42] for row in rows] == [[], [4, 10, 30]]
    held = read("selection", "support")["counts"]["held"]["network"]
    for sample, hits in zip("ABC", (308, 300, 0)):
        row = held[sample]
        assert row["tp"] == hits and row["tn"] == 934 - hits
        assert row["fp"] == row["fn"] == 0
    results = read("selection", "long")["tasks"]["B"]["all"]
    assert (results["positive"], results["draws"], results["errors_if_used"]) == (15539, 196608, 0)
    print("241   Two groups of 48 identical readings. Only the second pair has interior primes.")


def questions():
    case = read("question", "diagnostics")["example"]
    same_clues(case["centres"])
    rows = [[j for j in range(1, 42) if prime(p + j)] for p in case["centres"]]
    assert rows == case["interiors"] == [[], [12, 38], [12], [38]]
    # A uses the first two rows, B the last two. Each single check has the same
    # response distribution in A and B. The two checks together distinguish them.
    for j in range(1, 42):
        assert sum(j in r for r in rows[:2]) == sum(j in r for r in rows[2:])
    assert [(12 in r) == (38 in r) for r in rows] == [True, True, False, False]
    blind = read("question", "results")["pooled"]["blind"]
    assert blind["groups"] == 29711
    assert [round(100 * blind[s], 2) for s in ("learned", "uniform")] == [31.16, 31.02]
    print("242   One reading cannot distinguish the two mixtures. Checks at +12 and +38 can.")


def planning():
    data = read("sequence", "probe")
    case = data["routing"]
    offsets = list(map(int, case["names"]))
    assert sorted(offsets) == same_clues(case["centres"])
    x = [[int(prime(p + j)) for j in offsets] for p in case["centres"]]
    assert x == case["x"]
    y = case["y"]
    rows = tuple(range(4))
    assert sorted(y) == [0, 0, 1, 1]
    cols = tuple(range(len(offsets)))

    def stop(group):
        return 100 * max(sum(y[i] == label for i in group) for label in (0, 1))

    def branches(group, j):
        return [tuple(i for i in group if x[i][j] == r) for r in (0, 1)]

    # Total hundredths of a point over the remaining equally likely rows.
    @cache
    def value(group, available):
        return max([stop(group)] + [buy(group, available, j) for j in available])

    def buy(group, available, j):
        remaining = tuple(k for k in available if k != j)
        return sum(value(g, remaining) for g in branches(group, j) if g) - 8 * len(group)

    def play(group, tree):
        if tree == "Stop":
            return stop(group)
        j = case["names"].index(tree[0])
        return sum(play(g, t) for g, t in zip(branches(group, j), tree[1:])) - 8 * len(group)

    assert value(rows, cols) == play(rows, case["trees"]["learned"]) == 336
    assert [offsets[j] for j in cols if buy(rows, cols, j) == 336] == [20]
    for j, k in combinations(cols, 2):
        totals = [stop(h) for g in branches(rows, j) for h in branches(g, k)]
        assert sum(totals) <= 300
    assert data["four_mixed_partitions"] == {"1": 239}
    assert [data["route_stats"][a]["strict_optimal"] for a in ("learned", "two")] == [238, 239]
    print("243   +20 uniquely maximises the opening score. The recorded plan earns 0.84 per row.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all checks execute.")
    directions()
    selection()
    questions()
    planning()
