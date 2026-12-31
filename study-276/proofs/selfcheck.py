"""Exhaust small winner sets, completions and search orders using exact prices."""

from fractions import Fraction
from itertools import combinations, permutations, product


def subsets(items):
    for size in range(1, len(items) + 1):
        for subset in combinations(items, size):
            yield frozenset(subset)


def predicted_status(actions, survivors, hidden_count):
    """Possible existence answers and the actions guaranteed to remain winners."""
    if not survivors:
        return {False}, set()
    if hidden_count == 0:
        return {True}, set(survivors)
    if survivors == actions and hidden_count == 1:
        return {True}, set()
    return {False, True}, set()


def minimum(survivors, winners, fees):
    """Smallest number of additional rows and cheapest proof, separately."""
    if survivors.intersection(*winners):
        return None
    cheapest = {}
    for row, cost in zip(winners, fees, strict=True):
        excluded = survivors - row
        if excluded:
            cheapest[excluded] = min(cheapest.get(excluded, cost), cost)
    possible = []
    for size in range(1, min(len(cheapest), len(survivors)) + 1):
        for choice in combinations(cheapest, size):
            if frozenset().union(*choice) == survivors:
                possible.append((size, sum(cheapest[s] for s in choice)))
    return min(n for n, _ in possible), min(c for _, c in possible)


def shuffle_expectation(survivors, winners, fees):
    total = Fraction(0)
    for group in subsets(survivors):
        excluding = [i for i, row in enumerate(winners) if not group <= row]
        inside = sum(fees[i] for i in excluding)
        outside = sum(fees) - inside
        contribution = Fraction(outside, len(excluding) + 1)
        if excluding:
            contribution += Fraction(inside, len(excluding))
        total += contribution if len(group) % 2 else -contribution
    return total


def direct(survivors, winners, fees):
    """Stop at first conflict or exhaustion in every order."""
    bills, lengths = [], []
    for order in permutations(range(len(winners))):
        left = set(survivors)
        paid = 0
        for length, i in enumerate(order, start=1):
            paid += fees[i]
            left &= winners[i]
            if not left:
                break
        bills.append(paid)
        lengths.append(length)
    proof = None if survivors.intersection(*winners) else (min(lengths), min(bills))
    return proof, Fraction(sum(bills), len(bills))


def main():
    completions = states = boundaries = 0
    for k, max_h in ((2, 4), (3, 3), (4, 2)):
        actions = frozenset(range(k))
        possible = tuple(subsets(actions))
        for survivors in (frozenset(), *possible):
            for h in range(max_h + 1):
                fees = tuple(2 + i % 3 for i in range(h))
                answers = set()
                certain = set(actions)
                for winners in product(possible, repeat=h):
                    final = survivors.intersection(*winners)
                    answers.add(bool(final))
                    certain &= final
                    if h and survivors:
                        computed = (
                            minimum(survivors, winners, fees),
                            shuffle_expectation(survivors, winners, fees),
                        )
                        if computed != direct(survivors, winners, fees):
                            raise ValueError(("search price", survivors, winners, fees))
                        completions += 1
                if predicted_status(actions, survivors, h) != (answers, certain):
                    raise ValueError(("stopping", k, survivors, h))
                if h and survivors:
                    states += 1
                else:
                    boundaries += 1
    print("Exhaustive completions", completions, "partial tables", states)
    print("Additional stopping-rule boundary cases", boundaries)


if __name__ == "__main__":
    main()
