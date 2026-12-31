"""Finite checks of the weighted search formula.

Enumerate every location of the exclusion groups and each possible schedule of
the proposed search. Separately evaluate every adaptive choice under the hostile
distribution. All comparisons use integer arithmetic or exact fractions.
"""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations
from math import prod


@lru_cache(None)
def targets(cost, t):
    return tuple(
        (frozenset(ids), prod(cost[i] for i in ids))
        for ids in combinations(range(len(cost)), t)
    )


def value(cost, t):
    return sum(cost) - Fraction(
        sum(weight for _, weight in targets(cost, t + 1)),
        sum(weight for _, weight in targets(cost, t)),
    )


@lru_cache(None)
def adaptive(cost, t):
    """Compute both extremes over query choices, without using the formula."""
    if not t:
        return Fraction(), Fraction()
    choices = []
    for i, charge in enumerate(cost):
        hit = miss = 0
        for ids, weight in targets(cost, t):
            if i in ids:
                hit += weight
            else:
                miss += weight
        rest = cost[:i] + cost[i + 1 :]
        a, b = adaptive(rest, t - 1)
        u, v = adaptive(rest, t) if miss else (0, 0)
        choices.append(
            (
                charge + (hit * a + miss * u) / (hit + miss),
                charge + (hit * b + miss * v) / (hit + miss),
            )
        )
    return min(a for a, _ in choices), max(b for _, b in choices)


def check(cost, t):
    goal = value(cost, t)
    if adaptive(cost, t) != (goal, goal):
        raise ValueError(("adaptive", cost, t))
    rows = frozenset(range(len(cost)))
    totals = {ids: 0 for ids, _ in targets(cost, t)}
    denominator = 0
    pairs = 0
    for seed, weight in targets(cost, t):
        for rest in permutations(rows - seed):
            # The seed goes first in this deliberately fixed order.
            order = tuple(sorted(seed)) + rest
            denominator += weight
            for ids in totals:
                paid = 0
                missing = len(ids)
                for i in order:
                    paid += cost[i]
                    missing -= int(i in ids)
                    if missing == 0:
                        break
                totals[ids] += weight * paid
                pairs += 1
    if any(Fraction(total, denominator) != goal for total in totals.values()):
        raise ValueError(("mixed schedule", cost, t))
    return pairs


if __name__ == "__main__":
    cases = pairs = 0
    for h in range(1, 7):
        for cost in combinations_with_replacement((2, 3, 4), h):
            for t in range(1, h + 1):
                pairs += check(cost, t)
                cases += 1
    print("Exact price profiles and proof sizes", cases, "schedule/target pairs", pairs)
    print("Adaptive subproblems", adaptive.cache_info().currsize)
    for t in (1, 2, 3):
        print(
            "Prices 2, 3, 4 and proof size",
            t,
            "optimal worst expected charge",
            value((2, 3, 4), t),
        )
    for t in range(1, 5):
        expected = value((4,) * 18, t)
        if expected != Fraction(4 * 19 * t, t + 1):
            raise ValueError(("equal costs", t))
        print("18 hidden rows at price 4 and proof size", t, "charge", expected)
