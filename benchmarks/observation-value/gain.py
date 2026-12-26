"""Check the exact two-trial prediction by enumerating histories and fresh outcomes."""

from fractions import Fraction as F
from itertools import product

from contrasts import read
from exact import law


def evaluate(n, dist):
    full = (1 << n) - 1
    masks = [(x << n) | (x ^ full) for x in range(1 << n)]
    # Direct enumeration of the probe then the independent scored trial.
    value = F()
    for i in range(n):
        link = (1 << i) | (1 << (i + n))
        for x, probe in enumerate(masks):
            other = masks[x ^ (1 << i)]
            for (a, u), (b, v) in product(dist.items(), repeat=2):
                visible = probe & a
                keep = visible.bit_count() == 1 and (visible & link) != 0
                next_choice = probe if keep else other
                if next_choice & b:
                    value += u * v
    value /= len(masks) * n
    w, h = read(n, dist)
    baseline = sum(h) / len(masks)
    direct = value - baseline
    spectral = F(2, n) * sum(s.bit_count() * a * a for s, a in enumerate(w))
    energy = sum((h[x] - h[x ^ (1 << i)]) ** 2 for x in range(len(masks)) for i in range(n)) / (
        2 * n * len(masks)
    )
    assert direct == spectral == energy and (direct > 0) == (max(h) > min(h))
    # The experimenter knows the law except for a uniform hidden orientation.
    # By translation symmetry fix the first probe to all A. In specimen labels
    # this becomes masks[x] for a uniform x. Switching by z then gives x xor z.
    # Row n groups zero and multiple hits, which give the same empty report.
    conditional = [[F() for _ in masks] for _ in range(n + 1)]
    for x, probe in enumerate(masks):
        for raw, prob in dist.items():
            visible = raw & probe
            y = (visible.bit_length() - 1) % n if visible.bit_count() == 1 else n
            for z in range(len(masks)):
                conditional[y][z] += prob * h[x ^ z] / len(masks)
    assert all(sum(row[z] for row in conditional) == baseline for z in range(len(masks)))
    informed = sum(max(row) for row in conditional) - baseline
    perfect = max(h) - baseline
    assert 0 <= direct <= informed <= perfect
    assert (direct > 0) == (perfect > 0)
    return dict(
        gain=str(direct),
        baseline=str(baseline),
        after=str(value),
        optimal_one_report=str(informed),
        perfect=str(perfect),
    )


def check():
    cases = {}
    for n in (2, 3):
        for p in (F(1, 2), F(4, 7), F(7, 12), F(16, 27), F(2, 3), F(3, 4)):
            cases[f"{n} links, {p}"] = evaluate(n, law(n, n, p))
    assert F(cases["3 links, 7/12"]["gain"]) == F(1, 186624)
    assert F(cases["3 links, 7/12"]["optimal_one_report"]) == F(1, 20736)
    assert F(cases["3 links, 7/12"]["perfect"]) == F(1, 864)
    # A nonexchangeable control with an arbitrary mixture of deterministic patterns.
    cases["asymmetric"] = evaluate(4, {0: F(1, 5), 1: F(2, 5), 21: F(1, 10), 142: F(3, 10)})
    return cases


if __name__ == "__main__":
    print(check())
