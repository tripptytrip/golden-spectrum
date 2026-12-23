"""Read one sign panel. No catalogue, key, reference or other panel is used."""

from collections import Counter
from itertools import combinations
from math import gcd


def determinant(M):
    A = [list(r) for r in M]
    prev = sign = 1
    for i in range(len(A) - 1):
        j = next((j for j in range(i, len(A)) if A[j][i]), None)
        if j is None:
            return 0
        if i != j:
            A[i], A[j] = A[j], A[i]
            sign = -sign
        for j in range(i + 1, len(A)):
            for k in range(i + 1, len(A)):
                q, r = divmod(A[i][i] * A[j][k] - A[i][k] * A[j][i], prev)
                assert not r
                A[j][k] = q
        prev = A[i][i]
    return sign * A[-1][-1]


def relation(rows):
    a = [(-1) ** i * determinant(rows[:i] + rows[i + 1 :]) for i in range(8)]
    assert any(a) and all(v % 64 == 0 for v in a)
    assert all(sum(u * v for u, v in zip(a, c)) == 0 for c in zip(*rows))
    g = gcd(*a)
    return tuple(v // g for v in a), g // 64


def columns(panel):
    return [int("".join(t), 2) for t in zip(*(f"{x:0401b}"[::-1] for x in panel))]


def inspect(panel):
    if len(panel) != 401 or any(x < 0 or x >= 2**401 for x in panel):
        raise ValueError("expected 401 sign rows")
    col = columns(panel)
    edges = [
        (i, j)
        for i, j in combinations(range(401), 2)
        if abs(401 - 2 * (col[i] ^ col[j]).bit_count()) > 100
    ]
    deg = Counter(i for e in edges for i in e)
    # The older 831 example also has an isolated edge. Remove only such components.
    edges = [(i, j) for i, j in edges if deg[i] != 1 or deg[j] != 1]
    deg = Counter(i for e in edges for i in e)
    if sorted(deg.values()) != [3] * 4 + [4] * 3 or any(
        deg[i] == deg[j] for i, j in edges
    ):
        raise ValueError(
            "expected a complete bipartite graph on three and four switches"
        )
    seven = tuple(sorted(deg, key=lambda i: (-deg[i], i)))
    keys = []
    for r in panel:
        x = tuple(1 - 2 * ((r >> j) & 1) for j in seven)
        keys.append(tuple(b * x[0] for b in x))
    counts = Counter(keys)
    singles = tuple(i for i, v in enumerate(keys) if counts[v] == 1)
    repeated = [v for v in counts if counts[v] > 1]
    if len(repeated) != 4 or len(singles) != 4:
        raise ValueError("the expected eight row classes were not found")
    c, scale = relation(repeated + [keys[i] for i in singles])
    return (
        seven,
        singles,
        tuple(sorted(map(abs, c[:4]))),
        tuple(sorted(map(abs, c[4:]))),
        scale,
    )
