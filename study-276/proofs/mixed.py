"""Exact finite checks for the cyclic random-start rule, using integer arithmetic."""

from fractions import Fraction
from itertools import combinations_with_replacement, permutations


def check(prices):
    h = len(prices)
    total = sum(prices)
    twice = total**2 + sum(c * c for c in prices)
    sweeps = 0
    for order in permutations(range(h)):
        paid = 0
        weight = 0
        for i in order:
            paid += prices[i]
            weight += prices[i] * paid
        if 2 * weight != twice:
            raise ValueError(("weighted sum", prices, order))
        # Check each circle once by fixing row zero. Try every cut with
        # multiplicity equal to the fee for the first item after that cut.
        if order[0]:
            continue
        hits = [0] * h
        for r in range(h):
            start = order[r]
            bill = 0
            for target in order[r:] + order[:r]:
                bill += prices[target]
                hits[target] += prices[start] * bill
        if any(2 * x != twice for x in hits):
            raise ValueError(("mixed search", prices, order, hits))
        sweeps += 1
    return sweeps, Fraction(twice, 2 * total)


if __name__ == "__main__":
    cases = circles = schedules = 0
    for n in range(1, 7):
        for p in combinations_with_replacement((2, 3, 4), n):
            checked, bound = check(p)
            cases += 1
            circles += checked
            schedules += n * checked
    print("Exact cost profiles", cases, "orders", schedules, "circles", circles)
    print("Prices (2,3,4), minimax expected charge", check((2, 3, 4))[1])
