"""Enumerate placements and check the equal-price search formula exactly."""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations
from math import comb, factorial


@lru_cache(None)
def best_against_uniform_targets(h, t):
    """Expected remaining draws. All query choices have identical posterior odds."""
    if not t:
        return Fraction(0)
    hit = Fraction(t, h)
    rest = 1 + hit * best_against_uniform_targets(h - 1, t - 1)
    if t < h:
        rest += (1 - hit) * best_against_uniform_targets(h - 1, t)
    return rest


def check():
    cases = pairs = 0
    for h in range(1, 11):
        for t in range(1, min(4, h) + 1):
            target = Fraction(t * (h + 1), t + 1)
            if best_against_uniform_targets(h, t) != target:
                raise ValueError(("posterior", h, t))
            # Every possible set of marked positions, with one exclusion group
            # assigned to each. Replay all visible winner-set intersections.
            total = 0
            for positions in combinations(range(h), t):
                for labels in permutations(range(t)):
                    special = dict(zip(positions, labels, strict=True))
                    alive = set(range(t))
                    # One outsider ensures each row has a winner, even at t=1.
                    all_actions = alive | {t}
                    for i in range(h):
                        winners = (
                            all_actions - {special[i]} if i in special else all_actions
                        )
                        alive &= winners
                        if not alive:
                            break
                    if alive or i != positions[-1]:
                        raise ValueError(("intersection", special))
                    total += i + 1
                    pairs += 1
            if Fraction(total, comb(h, t) * factorial(t)) != target:
                raise ValueError(("direct", h, t))
            cases += 1
    print("Exact (h,t) profiles", cases, "labelled target placements", pairs)
    for t in range(1, 5):
        h = 18
        expected = best_against_uniform_targets(h, t)
        by_last = Fraction(
            sum(j * comb(j - 1, t - 1) for j in range(t, h + 1)), comb(h, t)
        )
        if by_last != expected or expected != Fraction(t * (h + 1), t + 1):
            raise ValueError(("block", t))
        print(
            "h",
            h,
            "t",
            t,
            "expected inspections",
            expected,
            "cost at four each",
            4 * expected,
        )


if __name__ == "__main__":
    check()
