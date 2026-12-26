"""Exact combinatorics of a second cyclic order on the same set of labelled states.

An order C lists original labels in reconstructed order. Its inverse R maps each
original label to a reconstructed rank. Boundary k lies just before rank k.
No numerical measurements or fitted weights are used here.
"""

import itertools
from dataclasses import dataclass


def ranks(c):
    result = [0] * len(c)
    for i, x in enumerate(c):
        result[x] = i
    return result


def widths(n):
    assert n >= 8 and (n & (n - 1)) == 0
    return [n >> k for k in range(1, n.bit_length())]


def seam(c):
    """Count crossings between original neighbours along shorter paths in C."""
    n = len(c)
    r = ranks(c)
    diff = [0] * (n + 1)

    def add(i, j):
        diff[i] += 1
        diff[j] -= 1

    for i, b in enumerate(r):
        a = r[i - 1]
        if (b - a) % n == n // 2:
            return None
        if (b - a) % n > n // 2:
            a, b = b, a
        if a < b:
            add(a + 1, b + 1)
        else:
            add(a + 1, n)
            add(0, b + 1)
    count = []
    v = 0
    for x in diff[:-1]:
        v += x
        count.append(v)
    if count.count(0) != 1:
        return None
    return count.index(0), count


@dataclass
class Arc:
    order: list
    rank: list
    start: list
    reach: int
    limit: int
    triple: int

    @property
    def applies(self):
        return self.reach >= 3 * len(self.order) // 4 and self.limit <= 3 and self.triple >= 0


def examine(c):
    """Find the first broken prefix, maximum early jump and a three-state witness."""
    n = len(c)
    r = ranks(c)
    a = c[0]
    start = [None, a]
    # start[k] is the first label on the original circle for a connected prefix.
    for k in range(1, n - 1):
        v = c[k]
        if v == (a - 1) % n:
            a = v
        elif v != (a + k) % n:
            break
        start.append(a)
    reach = len(start) - 1
    d = [abs(x - r[i - 1]) for i, x in enumerate(r)]
    limit = max(d[i] for i, x in enumerate(r) if min(x, r[i - 1]) < 3 * n // 4)
    triple = next((i for i in range(n) if d[i - 1] == d[i] == 2), -1)
    return Arc(c, r, start, reach, limit, triple)


def orientations(c, k):
    t = c[k:] + c[:k]
    yield t
    yield t[::-1]


def orient(c):
    mark = seam(c)
    assert mark is not None
    k, crossings = mark
    choices = [examine(t) for t in orientations(c, k)]
    good = [a for a in choices if a.applies]
    assert good
    arc = max(good, key=lambda a: a.reach)
    return k, crossings, arc


def perfect(c):
    """Up to orientation and starting point, take labels 0,-1,1,-2,2,-3,..."""
    n = len(c)
    sign = 1 if (c[2] - c[0]) % n == 1 else -1
    return all(
        x == (c[0] + sign * (i // 2 if i % 2 == 0 else -(i // 2 + 1))) % n for i, x in enumerate(c)
    )


def spacing(edges, n):
    if not edges:
        return None
    step = (edges[0] - edges[-1]) % n
    if step == 0 or step * len(edges) != n:
        return None
    if all(b - a == step for a, b in itertools.pairwise(edges)):
        return step, edges[0] % step
    return None


def transition_check(rank, thresholds):
    """Use parity of crossings of nested sets. Multiple crossings can cancel."""
    n = len(rank)
    marks = [0] * n
    for k in thresholds:
        marks[k] = 1
    for i in range(1, n):
        marks[i] += marks[i - 1]
    changed = [i for i, v in enumerate(rank) if (marks[v] - marks[rank[i - 1]]) % 2]
    return spacing(changed, n)


def predict(arc):
    """Predict common partitions as (reconstructed width, phase, true width, phase).

    Phase is measured from the chosen opening in the reconstructed order. In
    the original order it is the given state index. Complement is immaterial.
    """
    assert arc.applies
    n = len(arc.order)
    m = n // 2
    result = {(m, 0, m, arc.start[m] % m)}
    fallback = []
    # Only the half-width phase remains possible at every even width.
    for w in widths(n)[:-1]:
        h = w // 2
        edges = range(h, n, w)
        if edges[-1] <= arc.reach:
            # A common midpoint means the interval grows by h on each side.
            if all(arc.start[k] == (arc.start[h] - j * h) % n for j, k in enumerate(edges)):
                result.add((w, h, h, arc.start[h] % h))
        else:
            fallback.append(w)
            candidate = transition_check(arc.rank, edges)
            if candidate is not None:
                assert candidate[0] == h
                result.add((w, h, *candidate))
    # Alternating rank changes answer precisely on odd jumps.
    odd = [i for i, v in enumerate(arc.rank) if (v - arc.rank[i - 1]) % 2]
    final = spacing(odd, n)
    if final is not None:
        result.add((1, 0, *final))
    return result, fallback
