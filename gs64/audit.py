"""Optional check by direct determinants and ranks using python-flint."""

from pathlib import Path
import json
from flint import fmpz_mat, nmod_mat

spec = json.loads(Path("inputs/witness833.json").read_text())
other = json.loads(Path("inputs/other832.json").read_text())
indices = [104, 377, 305]
q = 197
G = fmpz_mat(198, 198)
for i in range(198):
    for j in range(198):
        if i == j:
            continue
        G[i, j] = 1 if q in (i, j) or pow((i - j) % q, 98, q) == 1 else -1
H = [[0] * 396 for _ in range(396)]
for i in range(198):
    for j in range(198):
        t = int(G[i, j])
        H[i][j] = t + int(i == j)
        H[i][j + 198] = H[i + 198][j] = t - int(i == j)
        H[i + 198][j + 198] = -H[i][j]
T = fmpz_mat(H)
assert T * T.transpose() == 396 * fmpz_mat(
    [[int(i == j) for j in range(396)] for i in range(396)]
)
for i, j in enumerate(spec["permutation"]):
    H[i][j] *= -1


def make(spec):
    row, col = map(set, (spec["row_flips"], spec["column_flips"]))
    U = [
        [
            v * (-1 if i in row else 1) * (-1 if j in col else 1)
            for j, v in enumerate(line)
        ]
        for i, line in enumerate(H)
    ]
    W = [[(1 - a) // 2 for a in line] for line in U]
    F = []
    for x in W:
        a, b, c = (x[j] for j in indices)
        v = sorted((a, b, c))[1]
        F.append(x + [v, a + b - v, a + c - v, b + c - v])
    return U, W, F


# Independent construction of the binary bits. Compute full sign determinants.
def direct(M, e):
    n = len(M)
    assert all(len(row) == n and set(row) <= {1, -1} for row in M)
    d = abs(int(fmpz_mat(M).det()))
    assert d == (3**e) << (n - 1)
    assert nmod_mat(M, 3).rank() == n - (e > 0)


def matrix(top, d):
    a, b, c = (d[j] for j in indices)
    full = d + [a + b - d[396], a + c - d[396], b + c - d[396]]
    bits = top + [[(x >> i) % 2 for x in full] for i in range(4)]
    return [[1] * 401] + [[1] + [1 - 2 * x for x in row] for row in bits]


top = make(spec)[2]
for i in range(9):
    table = Path(f"inputs/panel{i}.txt").read_text().splitlines()
    for e in (0, 545, 832, 833):
        direct(matrix(top, [int(c, 16) for c in table[e]]), e)
print(
    "GS62 fixed groups. All nine profiles at four depths passed 36 full determinants and ranks."
)
for rec in other:
    r = dict(spec)
    r.update(rec)
    direct(matrix(make(r)[2], rec["digits"]), 832)
print("All eight earlier 832 constructions passed direct tests.")

from path import at

test = [(6, 7, 5, 0), (9, 7, 5, 12), (4, 6, 5, 3)]
for E in (0, 1, 3, 130):
    for q in test:
        for e in sorted({0, E // 2, E}):
            panel = at(E, q, e)
            M = [
                [1 - 2 * ((mask >> j) & 1) for j in range(11 + 3 * E)] for mask in panel
            ]
            direct(M, e)
            if e < E:
                later = at(E, q, e + 1)
                assert (
                    sum((x ^ y).bit_count() for x, y in zip(panel, later, strict=True))
                    == 1
                )
    print(
        "One-sign construction at order",
        11 + 3 * E,
        "passed at",
        sorted({0, E // 2, E}),
    )
