"""Retrospective comparison with the GS60/61 depth-831 example."""

from itertools import combinations
from pathlib import Path
import json
from design import frame, special, lower, picks
from certificate import corner
from corners import local
from recognize import columns, inspect


def compare():
    old = json.loads(Path("inputs/witness831.json").read_text())
    raw = frame(dict(permutation=old["permutation"], row_flips=[], column_flips=[]))
    # GS60 used a first binary row of ones. Later rows compare to the first.
    start = (1 << 396) - 1
    fixed = []
    for x in [start] + [(row ^ raw[0]) & start for row in raw[1:]]:
        bits = [(x >> j) & 1 for j in picks]
        v = int(sum(bits) > 1)
        last = [v] + [a + b - v for a, b in combinations(bits, 2)]
        fixed.append(x + sum(t << (396 + j) for j, t in enumerate(last)))
    panel = [0] + fixed + lower(old["digits"])
    c = columns(panel)
    pairs = {
        (i, j): abs(401 - 2 * (c[i] ^ c[j]).bit_count())
        for i, j in combinations(range(401), 2)
    }
    edges = {(i, j) for (i, j), v in pairs.items() if v > 100}
    expected = {(i, j) for i in special[:3] for j in special[3:]}
    assert edges == expected | {(197, 400)} and pairs[197, 400] == 393
    assert (
        min(pairs[e] for e in expected) == 195
        and max(pairs[e] for e in expected) == 201
    )
    switches, rows, top, bottom, scale = inspect(panel)
    assert set(switches) == set(special) and rows == tuple(range(397, 401))
    assert top == (3, 5, 6, 7) and bottom == (1, 2, 4, 8) and scale == 1
    weights, _ = local([corner(x) for x in panel[-4:]])
    assert tuple(-i for i in weights) == (7, 5, 6, 3, 1, 2, 4, 8)
    print(
        "GS60/61 depth 831. The same balances and an isolated pair with inner product magnitude 393."
    )
    return panel


if __name__ == "__main__":
    compare()
