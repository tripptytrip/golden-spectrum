"""Three-state checks of the criterion for every informative signal to help."""

from collections import Counter
from itertools import product


def check():
    # Equal prior. Columns are actions, rows are states, payoffs in {0,1,2}.
    # For a binary signal take likelihoods (32+h)/64 and (32-h)/64.
    # All nonzero centred h of height <=4, modulo reversing the two outcomes.
    probes = [
        (x, y, -x - y)
        for x, y in product(range(-4, 5), repeat=2)
        if abs(x + y) <= 4 and (x, y) > (0, 0)
    ]
    columns = list(product(range(3), repeat=3))
    table = {
        a: [32 * sum(a) + a[0] * x + a[1] * y + a[2] * z for x, y, z in probes] for a in columns
    }
    results, ties = Counter(), Counter()
    for a, b, c in product(columns, repeat=3):
        scores = [sum(a), sum(b), sum(c)]
        top = max(scores)
        opt = [u for u in (a, b, c) if sum(u) == top]
        # On the centred plane the first two coordinates determine the third.
        displacements = {(u[0] - opt[0][0], u[1] - opt[0][1]) for u in opt}
        if any(x * v != y * u for x, y in displacements for u, v in displacements):
            dim = 2
        else:
            dim = int(len(displacements) > 1)
        ties[len(opt)] += 1
        results[dim] += 1
        smallest = 10000
        for u, v, w in zip(table[a], table[b], table[c], strict=True):
            gain = (
                max(u, v, w)
                + max(64 * scores[0] - u, 64 * scores[1] - v, 64 * scores[2] - w)
                - 64 * top
            )
            assert gain >= 0
            smallest = min(gain, smallest)
        assert (smallest > 0) == (dim == 2)
    # A rank-one contrast d is orthogonal to (d1-d2,d2-d0,d0-d1).
    # Its height is at most 4, and all strict inequalities stay strict since
    # 3 * 4 * 2 < 32. In rank zero every such weak signal is useless.
    assert sum(results.values()) == 3**9
    return dict(
        tables=sum(results.values()),
        probes=len(probes),
        comparisons=len(probes) * sum(results.values()),
        counts_by_rank={str(i): results[i] for i in range(3)},
        counts_by_optimal_actions={str(i): ties[i] for i in range(1, 4)},
    )


if __name__ == "__main__":
    print(check())
