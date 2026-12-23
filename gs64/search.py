"""Optional search. Recreate the nine series from the original GS62 solutions.
Requires NumPy, SciPy, a C++20 compiler and a BLAS with one thread for this run.
The default proof never relies on the search or its floating point arithmetic.
"""

from pathlib import Path
import subprocess, tempfile
import numpy as np
from scipy.optimize import brentq
from design import construction
from panels64 import I, load, root, key, dot
from corners64 import profile, legal

B = np.array(
    [[(row >> j) & 1 for j in range(397)] for row in construction(root, 833)[:396]],
    dtype=np.int32,
)
inverse = np.linalg.inv(B[:, :396])
k = list(map(int, (root / "cofactors.txt").read_text().split()))
old = np.array(
    [
        [int(x, 16) for x in line]
        for line in (root / "digits.txt").read_text().splitlines()
    ]
    + [load(832), load(833)],
    dtype=np.int32,
)
J = [j for j in range(397) if j not in I]
K = sum(abs(k[j]) for j in J)


def score(q):
    return sum(k[i] * x for i, x in zip(I, q))


def project(m, base):
    # Round coefficients, then add actual integral rows of B.
    coeff = ((m - base)[:, :396] @ inverse).round().astype(np.int32)
    return base + coeff @ B


def general(q):
    off = score(q)
    gap = 15 * sum(k[j] for j in J)
    centres = np.zeros((833, 397))
    centres[:, I] = q
    centres[:, J] = 7.5 + np.outer(
        [(2 * 3**e - 2 * off - gap) / (2 * K) for e in range(833)],
        np.sign([k[j] / K for j in J]),
    )
    return project(centres, old[:833])


def endpoint(q):
    # Try both clipped linear and smooth saturating centres for the last depth.
    free = np.array([k[j] / 3**833 for j in J])
    target = 1 - score(q) / 3**833 - 7.5 * sum(free)
    directions = []
    for method in ("clip", "tanh"):
        for cut in (
            4.6,
            5,
            5.5,
            5.8,
            6,
            6.3,
            6.6,
            7,
            7.5,
            8,
            8.5,
            9,
            10,
            11,
            12,
            15,
            20,
        ):
            if cut * sum(abs(free)) < abs(target):
                continue

            def f(u):
                return (
                    np.sign(target)
                    * cut
                    * (
                        np.tanh(free * u)
                        if method == "tanh"
                        else np.clip(free * u, -1, 1)
                    )
                )

            directions.append(f(brentq(lambda u: free @ f(u) - target, 0, 1e9)))
    directions.append(np.sign(free) * target / sum(abs(free)))
    centres = np.zeros((len(directions), 397))
    centres[:, I] = q
    centres[:, J] = np.array(directions) + 7.5
    return project(centres, old[833])


def improve(program, q, initial, mode):
    payload = (
        np.array(I + q, dtype=np.int32).tobytes() + B.tobytes() + initial.tobytes()
    )
    return (
        subprocess.run(
            [program, mode], input=payload, stdout=subprocess.PIPE, check=True
        )
        .stdout.decode("ascii")
        .splitlines()
    )


def search():
    options = {}
    for q in legal():
        options.setdefault(profile(q), []).append(q)
    targets = [max(options[label], key=score) for label in sorted(options, key=sum)]
    targets[-1] = key(load(833))
    with tempfile.TemporaryDirectory() as tmp:
        program = Path(tmp) / "improve"
        subprocess.run(
            ["g++", "-std=c++20", "-O3", "-march=native", "improve.cpp", "-o", program],
            check=True,
        )
        for i, q in enumerate(targets):
            lines = improve(program, q, general(q), "base")
            if i == 8:
                lines.append("".join("%x" % v for v in old[833]))
            else:
                lines += improve(
                    program, q, endpoint(q), "sample" if i == 6 else "last"
                )
            assert len(lines) == 834
            for e, line in enumerate(lines):
                d = [int(x, 16) for x in line]
                assert len(d) == 397 and key(d) == q and dot(k, d) == 3**e
            same = lines == (root / f"panel{i}.txt").read_text().splitlines()
            print(
                "Series",
                i,
                "checked",
                len(lines),
                "matches saved digits",
                same,
                flush=True,
            )


if __name__ == "__main__":
    search()
