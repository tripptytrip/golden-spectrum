"""Exact construction for GS65. Row labels are one-based.
A column is the set of labels bearing +1. Every column contains label 3.
"""
from itertools import combinations
from dataclasses import dataclass


@dataclass
class Block:
    weights: tuple
    fixed: tuple
    columns: tuple

    def weight(self, labels):
        return sum(self.weights[j-1] for j in labels)

    def cuts(self):
        return {frozenset(c.intersection(self.fixed)): c for c in self.columns}


def subsets(labels):
    for size in range(len(labels)+1):
        for part in combinations(labels, size):
            yield frozenset(part)


def seed():
    # All equal divisions of 1..8, oriented with 3 positive.
    c = [s for s in subsets(range(1,9)) if 3 in s and sum(s) == 18]
    f = (3,5,6,7)
    return Block(tuple(range(1,9)), f, tuple(sorted(c, key=lambda s: sum(s.intersection(f)))))


def represent(value, labels):
    # The labels outside the fixed set still have their own weights.
    chosen = set()
    for j in reversed(labels):
        if value >= j:
            value -= j
            chosen.add(j)
    assert value == 0
    return chosen


def wide(n):
    """The fixed half of the rows, taking the outer pair in each new four."""
    return (3,5,6,7,*(j for j in range(9,n+1) if j % 4 in (0,1)))


def ordinary(n):
    fixed = set(wide(n))
    return [j for j in range(1,n+1) if j not in fixed]


def recipe(n):
    # Entries are (set of new indices reversed, change in old positive sum).
    q = {i for i in range(1,n+1) if i % 4 in (0,1)}
    patterns = [({1}, n+1)]
    for j in range(2,n):
        if j in q:
            patterns.append(({1,n-1,j}, j+2))
        else:
            patterns.append(({1,j}, 1-j))
    return q, [(set(range(1,n+1)),0)] + sorted(patterns, key=lambda pair: pair[1])


def extend(block, variant="standard"):
    n = len(block.weights)
    f = block.fixed
    free = [i for i in range(1,n+1) if i not in f]
    assert all(block.weights[i-1] == i for i in free)
    old_total = sum(block.weights)//2
    wings = sorted((s for s in subsets(f) if 3 in s),
                   key=lambda s: (block.weight(s), sorted(s)))
    w = list(block.weights) + list(range(n+1,2*n+1))
    q, pairs = recipe(n)
    if variant == "larger" and n == 8:
        # Same free weights. Label 9 now has weight 17.
        assert n == 8
        w[8] = 17
        q = {1,2,3,8}
        pairs = [({1,4,5,6,8},-6),({1,3,4,5},3),({1,2,4,5},2),
                 ({1,7},2),({1,6},3),({1,5},4),({1,4},5),({1},17)]
    elif variant == "larger":
        # Change only the first new fixed weight. Two exchanges balance the tail.
        w[n] += n
        q ^= {2,3,5,n//2}
        pairs = [(set(range(1,n+1)),0),({1},2*n+1)]
        for j in range(2,n):
            pairs.append(({1,n-1,j},n+j+2) if j in q else ({1,j},n+1-j))
    elif variant == "repeat":
        # Raise the first and lower the last new outer weight by one.
        w[n] += 1
        w[-1] -= 1
        pairs = [(rev, change+int(n not in rev)) for rev, change in pairs]
    else:
        assert variant == "standard"
    tail = frozenset(n+i for i in q)
    cols = [c | tail for c in block.columns]
    for cut,(rev,change) in zip(wings, pairs, strict=True):
        value = old_total + change - block.weight(cut)
        if len(rev) == n:
            assert cut == {3} and change == 0
            old = cut | set(ordinary(n))
        else:
            old = cut | represent(value,free)
        new = frozenset(n+i for i in (q ^ rev))
        cols.append(old | new)
    return Block(tuple(w), (*f,n+1), tuple(cols))


def make(n, variant="standard"):
    assert n >= 8 and n & (n-1) == 0
    assert variant == "standard" or n >= 16
    b = seed()
    while len(b.weights) < n:
        size = len(b.weights)
        use = 2*size == n
        b = extend(b,variant if use else "standard")
    return b


def signs(b):
    return [[1 if i in c else -1 for c in b.columns] for i in range(1,len(b.weights)+1)]


def sign_rows(b):
    return ["".join("+" if s == 1 else "-" for s in row) for row in signs(b)]


def by_fours(n):
    """Alternative nested bases for every multiple of four from eight."""
    assert n >= 8 and n % 4 == 0
    b = seed()
    for m in range(8,n,4):
        f = frozenset(wide(m))
        g = ordinary(m)
        T = m*(m+1)//4
        q = {m+1,m+4}
        cols = [c | q for c in b.columns]
        for cut,rev,value in [(f,{1},m-2), ({3},{1,2},T-4),
                              ({3,5},{1,3},T-10), ({3},{1,2,3,4},T-3)]:
            tail = q ^ {m+j for j in rev}
            cols.append(frozenset(cut | represent(value,g) | tail))
        b = Block(tuple(range(1,m+5)), wide(m+4),tuple(cols))
    return b
