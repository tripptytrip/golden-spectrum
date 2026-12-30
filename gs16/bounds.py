"""Local finite checks for the 17-coordinate impossibility proof.
Enumerates all shapes, then uses relabelling of the t positions to fix
one triple of each shape when checking the possible neighboring triples.
"""
import csv
from itertools import combinations, combinations_with_replacement
from math import comb
from pathlib import Path


def write(file, header, rows):
    with Path(file).open('w', newline='') as f:
        c = csv.writer(f, lineterminator='\n')
        c.writerow(header.split())
        c.writerows(rows)


def shapes(t):
    return [s for s in combinations_with_replacement(range(t+1), 3)
            if s[0]+s[1] >= 4 and sum(s) <= t]


def supports(t, shape):
    """All unordered triples of disjoint subsets of the prescribed sizes."""
    def add(chosen, available):
        i = len(chosen)
        if i == 3:
            yield chosen
            return
        for s in combinations(available, shape[i]):
            m = sum(1 << j for j in s)
            if i and shape[i-1] == shape[i] and chosen[-1] >= m:
                continue
            yield from add(chosen+(m,), available.difference(s))
    return list(add((), set(range(t))))


def cross(a, b):
    return min((x ^ y).bit_count() for x in a for y in b)


def layer(t, j, s):
    # One position outside the t positions was removed.
    return ((17-t)*s.count(j) + (t-j+1)*s.count(j-1) + (j+1)*s.count(j+1))


def cap(t, j):
    return (1 << (16-t))*comb(t, j)


def packing():
    rows = []
    for t in (6, 7, 8, 9):
        for s in shapes(t):
            row = [layer(t, j, s) for j in range(4)]
            b0, b1, b2, b3 = row
            rows.append([t, *s, *row, 5*b2+2*b3])
            if t == 6:
                assert b2 == 33
            if t == 8 and s[0] > 0:
                # Every singleton needs neighbors with at least two 2-blocks.
                baseline = 14 - 4*(s[0] == 1) + 4*(s[1] == 2)
                assert b2 >= baseline
                if b2 == baseline:
                    assert s in ((1, 3, 4), (2, 2, 4))
                    assert b1 >= 9*(s[0] == 1)
            if t == 9:
                assert 5*b2 + 2*b3 >= 93 - 85*(s[0] == 0) - 37*(s[0] == 1)
                assert b0 >= 8*(s[0] == 0)
    write('layers.csv', 't a b c B0 B1 B2 B3 weighted9', rows)
    assert 33*512 > cap(6, 2)
    assert 14*512 == cap(8, 2) and 9*256 > cap(8, 1)
    zeros = cap(9, 0)//8
    assert zeros == 16 and 93*512-122*zeros > 5*cap(9, 2)+2*cap(9, 3)
    # For any ten selected unit positions, count one row at a time.
    for i in range(11):
        v = (i,)
        cost = 13*layer(10, 0, v) + 2*layer(10, 2, v) + layer(10, 3, v)
        assert cost >= 40 - 9*i
    assert 40*1536-9*10*512 > 13*cap(10, 0)+2*cap(10, 2)+cap(10, 3)
    print('Layer costs and capacities passed for all', len(rows), 'shapes and all 11 weights on ten columns.')


def neighbors(t):
    blocks = {s: supports(t, s) for s in shapes(t)}
    rows = []
    threes = (3, 3, 3)
    for s, variants in blocks.items():
        a = variants[0]
        for r, candidates in blocks.items():
            d = [cross(a, b) for b in candidates]
            high = sum(v >= 4 for v in d)
            near = sum(v >= 3 for v in d)
            rows.append([t, *s, *r, len(candidates), high, near])
            if high:
                assert t == 9 and s == r == threes
            if near and t == 7:
                assert {s, r} == {(1, 3, 3), (2, 2, 2)}
            if near and t == 8:
                assert s[0] > 0
                if s[0] == 1:
                    assert r[1] == 2
            if near and t == 9:
                if s[0] == 1:
                    assert r != threes
                if s == r == threes:
                    assert high == near
    print(t, 'unit positions,', sum(map(len, blocks.values())), 'possible triples,',
          sum(r[7] for r in rows), 'comparisons with a fixed representative of each shape.')
    return blocks, rows


def seven(groups):
    # Each occupied center has at most 1 or 3 occupied neighbors.
    for s, group in groups.items():
        adj = [b for v in groups.values() for b in v if cross(group[0], b) >= 3]
        bound = {(2, 2, 2): 1, (1, 3, 3): 3, (2, 2, 3): 0}[s]
        assert not any(all(cross(x, y) >= 2 for x, y in combinations(v, 2))
                       for v in combinations(adj, bound+1))
    # No nine neighbors can coexist around an empty center.
    for x in range(10):                 # 133
        for y in range(10-x):           # 222
            z = 9-x-y                    # 223
            if x > 7:
                continue
            pairs = 3*y+2*z
            # Singleton positions forbid every pair through them.
            # One 3-block forbids its three internal pairs, two distinct
            # 3-blocks forbid at least five. Do not add overlapping losses.
            usable = min(comb(7-x, 2), 21 - (5 if z >= 2 else 3 if z else 0))
            assert pairs > usable
    for n222 in range(513):
        edges = min(n222, 3*(512-n222))
        assert 512*10 > 512*8 + 2*edges
    print('Seven columns. At most eight occupied neighbors around an empty cell.')
    print('Seven columns. At most 384 edges between occupied cells, too few for 512 triples.')


def nine(groups):
    # Check every four mutually orthogonal triples up to fixing the first.
    shapes3 = groups[(3, 3, 3)]
    a = shapes3[0]
    rem = [b for b in shapes3 if cross(a, b) == 4]
    assert len(rem) == 36
    count = 0
    all_pairs = set(combinations(range(9), 2))
    adjacent = [(s, b) for s, v in groups.items() for b in v if cross(a, b) >= 3]
    for trio in combinations(rem, 3):
        if not all(cross(b, c) == 4 for b, c in combinations(trio, 2)):
            continue
        count += 1
        pairs = [e for b in (a, *trio) for mask in b
                 for e in combinations([j for j in range(9) if mask >> j & 1], 2)]
        assert len(pairs) == len(set(pairs)) == 36 and set(pairs) == all_pairs
        assert all(s[0] == 0 for s, b in adjacent if all(cross(b, c) >= 3 for c in trio))
    assert count > 0
    # k, has empty block, has singleton block. A cell with k>=2 uses only 333.
    states = [(k, 0, 0) for k in range(5)] + [(1, 1, 0), (1, 0, 1)]
    for k, z, u in states:
        for h, w, v in states:
            if k >= 2 and h >= 2 and k+h > 4:
                continue
            if (u and h >= 2) or (v and k >= 2):
                continue
            if (k == 4 and h == 1 and not w) or (h == 4 and k == 1 and not z):
                continue
            assert k+h+u+v <= 4+z+w
    print('Nine columns.', count, 'four-triple configurations with the first partition fixed.')
    print('All cover the 36 pairs. Every possible edge obeys the occupancy inequality.')


def main():
    if not __debug__:
        raise RuntimeError('Run without -O')
    packing()
    table = []
    for t in (7, 8, 9):
        blocks, rows = neighbors(t)
        table.extend(rows)
        if t == 7:
            seven(blocks)
        if t == 9:
            nine(blocks)
    write('adjacency.csv', 't a b c d e f candidates same_cell adjacent_cell', table)


if __name__ == '__main__':
    main()
