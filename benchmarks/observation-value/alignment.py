"""Finite checks of the distinction between identifiable states and useful signals."""

from collections import Counter
from fractions import Fraction as F
from itertools import product

from contrasts import walsh


def exhaustive():
    # Three hidden signs, uniform. Every binary payoff f(g xor a) and every
    # deterministic binary observation h(g), with and without observing h.
    values = list(product((0, 1), repeat=8))
    support = {v: sum(1 << s for s, t in enumerate(walsh(v)) if s > 0 and t) for v in values}
    tally = Counter()
    for v in values:
        for h in values:
            # For one signal outcome, sum the payoffs of each fixed action.
            u = [sum(v[g ^ x] for g in range(8) if h[g]) for x in range(8)]
            # The other outcome contributes sum(v)-u[x] before normalising.
            change = max(u) - min(u)
            assert (change > 0) == bool(support[v] & support[h])
            if change:
                key = "useful"
            elif len(set(h)) == 1:
                key = "constant_signal"
            elif len(set(v)) == 1:
                key = "constant_task"
            else:
                key = "nonconstant_but_unhelpful"
            tally[key] += 1
    return dict(checked=sum(tally.values()), **tally)


def repeated():
    # A free observation names a random coordinate and shows its exact bit.
    # The task asks for the parity of the whole vector. Compare the exact
    # posterior winner calculation with the probability all bits have appeared.
    result = []
    for n in range(2, 6):
        states = range(1 << n)
        for steps in range(n + 2):
            seen = Counter()
            for ids in product(range(n), repeat=steps):
                mask = 0
                for j in ids:
                    mask |= 1 << j
                seen[mask] += 1
            wins = 0
            for mask, count in seen.items():
                answers = Counter((g & mask, g.bit_count() % 2) for g in states)
                wins += count * sum(
                    max(answers[x, 0], answers[x, 1]) for x in {g & mask for g in states}
                )
            value = F(wins, (1 << n) * n**steps) - F(1, 2)
            assert value == F(seen[(1 << n) - 1], 2 * n**steps)
            assert (value > 0) == (steps >= n)
            result.append(dict(bits=n, observations=steps, value=str(value)))
    return result


def check():
    return dict(three_bits=exhaustive(), repeated_parity=repeated())


if __name__ == "__main__":
    print(check())
