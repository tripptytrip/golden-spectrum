"""Two separate one-percent error caps. Every comparison uses integers."""

import json
from math import comb
from pathlib import Path

from rotate import panel
from sampling import laws

DATA = Path(__file__).resolve().parent / "data"


def rotating(k, n, t, r):
    # If there are exactly t singleton hits, choose even with probability r/8.
    d, a, b, x, z, w = panel(k)
    odd = 8 * sum(comb(n, j) * a**j * b ** (n - j) for j in range(t)) + r * comb(
        n, t
    ) * a**t * b ** (n - t)
    even = max(
        w ** (n - l)
        * sum(comb(l, j) * x**j * z ** (l - j) * (8 - r if j == t else 8) for j in range(t, l + 1))
        for l in range(n + 1)
    )
    den = 8 * d**n
    assert 100 * max(odd, even) < den
    # The previous sample size. Mix the even mechanisms 19:1, and average
    # the two error probabilities with weights 1/3 for odd and 2/3 for even.
    h = n - 1
    lo = sum(
        comb(h, j)
        * min((20 * a) ** j * (20 * b) ** (h - j), 2 * (19 * x) ** j * (19 * z + w) ** (h - j))
        for j in range(h + 1)
    )
    dd = 3 * (20 * d) ** h
    assert 100 * lo > dd
    return dict(k=k, n=n, t=t, eighths=r, odd=odd / den, even=even / den, lower=lo / dd)


def fixed_test(k, n):
    # The best even error with odd error <= 1%, by allocating that budget
    # to outcomes in order of likelihood ratio. Odd and even use a common scale.
    d, a, b, x, z = laws(100, k, "fixed")
    den = d**n
    budget = den
    tail = (x + z) ** n
    f = b**n
    g = z**n
    j = 0
    while budget >= 100 * f:
        budget -= 100 * f
        tail -= g
        f = f * (n - j) * a // ((j + 1) * b)
        g = g * (n - j) * x // ((j + 1) * z)
        j += 1
    num = 100 * f * tail - budget * g
    div = 100 * f * den
    # A weighted lower bound with unnormalised weights g,f. At j either
    # action has the same weighted loss. The earlier tail has smaller odd cost.
    dual = g * ((den - budget) // 100) + f * tail
    assert (num * 100 <= div) == (100 * dual <= (g + f) * den)
    return num * 100 <= div, dict(
        n=n,
        t=j,
        choose_even_at_t=budget / (100 * f),
        even=num / div,
        weighted_bound=dual / ((g + f) * den),
    )


def fixed(k):
    if k <= 50:
        return None
    lo, hi = 0, 1
    while not fixed_test(k, hi)[0]:
        lo, hi = hi, 2 * hi
    while hi > lo + 1:
        mid = (hi + lo) // 2
        if fixed_test(k, mid)[0]:
            hi = mid
        else:
            lo = mid
    ok, at = fixed_test(k, hi)
    failed, prev = fixed_test(k, lo)
    assert ok and not failed
    return dict(at=at, previous=prev)


def main():
    results = []
    for case in [(50, 30, 9, 1), (51, 29, 9, 0), (60, 19, 6, 6)]:
        item = dict(rotating=rotating(*case), fixed=fixed(case[0]))
        print(item, flush=True)
        results.append(item)
    (DATA / "both.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
