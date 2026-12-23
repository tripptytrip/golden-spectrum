"""Optional check by direct determinants and ranks using python-flint."""

from pathlib import Path
import json
from flint import fmpz_mat, nmod_mat

spec = json.loads(Path("inputs/witness833.json").read_text())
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


# Rebuild the quadratic as a sum of products of affine forms.
# This check uses none of the output of quadratic.py.
_, W, F = make(spec)
k = list(map(int, Path("inputs/cofactors.txt").read_text().split()))
assert abs(int(fmpz_mat(W).det())) == abs(k[-1])
assert (fmpz_mat([row[:397] for row in F]) * fmpz_mat([k]).transpose()).is_zero()
assert sum(x * y for x, y in zip(spec["digits"], k)) == 3**833
print("Direct determinant magnitude equals the last absolute cofactor")
z = json.loads(Path("inputs/inequality.json").read_text())
unit = z["unit"]
P = sum(max(0, k[j]) for j in range(396) if j not in indices)


# Each row is a linear form on (y, s, 1). Work in unshifted coordinates.
def basis(i):
    return [int(i == j) for j in range(398)]


one = basis(397)
left = []
right = []
for j, col in enumerate(list(zip(*W)) + [(0,) * 396]):
    x = list(col) + [1, spec["digits"][j] if j < 396 else 0]
    a, b = (4, 5) if j in indices else (0, 9)
    c = (2 * k[j] + int(j in indices) * k[-1]) if j < 396 else -2 * sum(k)
    q = -((-z["price"] * c) // (2 * P))
    left.extend([x, [v - a * w for v, w in zip(x, one)]])
    right.extend(
        [[-q * w for w in one], [z["box"][j] * (v - b * w) for v, w in zip(x, one)]]
    )
for j, g in enumerate(z["g"]):
    r, h = z["plus"][j], z["minus"][j]
    shifted = [a - g * b for a, b in zip(basis(j), one)]
    left.append(shifted)
    right.append([-(r + h) * v - (r - h) * w for v, w in zip(shifted, one)])
left.append(one)
right.append([0] * 397 + [z["price"] * (3**833 + 3 * k[-1]) // P - 180 * unit])
M = fmpz_mat(left).transpose() * fmpz_mat(right)
H = M + M.transpose()
print("Checking det(t I + H) in unshifted coordinates", flush=True)
poly = (-H).charpoly()
assert (
    poly.degree() == 398
    and len(poly.coeffs()) == 399
    and all(c > 0 for c in poly.coeffs())
)
print("All 399 coefficients positive. No nonpositive eigenvalue.")
