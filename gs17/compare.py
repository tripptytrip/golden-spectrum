"""Reconstruct the two GS16 occurrences of geometry from the original files.
The comparison with Atlas uses exact incidences throughout. Python 3.10+.
"""
from collections import Counter, defaultdict
import csv
from itertools import combinations, permutations, product
import json
from math import comb, factorial
from pathlib import Path
import re

if not __debug__:
    raise RuntimeError('Use an interpreter with assertions enabled.')
GS16 = Path(__file__).resolve().parent.parent / 'gs16'
ATLAS = json.loads(Path(__file__).with_name('atlas.json').read_text())


def emit(name, header, rows):
    with Path(name).open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def read(name):
    with (GS16/name).open() as f:
        return list(csv.DictReader(f))


def points(bits):
    return tuple(i for i in range(bits.bit_length()) if bits & (1 << i))


def system(lines):
    return tuple(sorted(sum(1 << i for i in line) for line in lines))


def plane_picture():
    # Parse the actual labels printed on p. 6. Point n+1 there is Atlas point n.
    src = (GS16/'note'/'optimal.tex').read_text()
    diagram = re.findall(r'\\squaregrid\{(\w+)\}\{([^}]+)\}', src)
    grids = [re.sub('[^1-9ABC]', '', body) for _, body in diagram]
    assert len(grids) == 5 and grids[0] == '123456789'
    names = ['Rows', 'Columns', 'Diagonal 1', 'Diagonal 2']
    blocks = {tuple(v): int(k) for k, v in ATLAS['blocks'].items()}
    rows = []
    for direction, grid in zip(names, grids[1:]):
        assert len(grid) == 9
        for c in 'ABC':
            line = tuple(i for i, symbol in enumerate(grid) if symbol == c)
            idx = blocks[line]
            rows.append([direction, c, idx, *line, *(x+1 for x in line)])
    assert sorted(r[2] for r in rows) == list(range(12))
    emit('correspondence.csv', 'GS16_family letter atlas_block atlas_a atlas_b atlas_c GS16_a GS16_b GS16_c', rows)
    paircount = Counter(pair for line in blocks for pair in combinations(line, 2))
    assert len(paircount) == 36 and set(paircount.values()) == {1}
    assert set(Counter(i for line in blocks for i in line).values()) == {4}
    assert [ATLAS['plane'][k] for k in ('v', 'b', 'k', 'r', 'lambda')] == [9, 12, 3, 4, 1]
    # Third point on the line. For x=y, the Steiner operation returns x.
    for line in blocks:
        for x, y, z in permutations(line):
            assert 3*((-(x//3)-(y//3)) % 3) + (-x-y) % 3 == z
    print('All 12 printed lines match Atlas with its indices increased by one. All 36 point pairs occur once.')
    return tuple(blocks)


def complete_cells():
    # All unordered partitions into three triples of the nine test positions.
    blocks = [sum(1 << i for i in l) for l in combinations(range(9), 3)]
    partitions = [(x, y, 511 ^ x ^ y) for x, y in combinations(sorted(blocks), 2)
                  if x & y == 0 and y < (511 ^ x ^ y)]
    assert len(partitions) == 280
    # Two partitions may coexist exactly when every cross distance is four.
    graph = [set() for _ in partitions]
    for i, j in combinations(range(len(graph)), 2):
        if all((x ^ y).bit_count() == 4 for x in partitions[i] for y in partitions[j]):
            graph[i].add(j)
            graph[j].add(i)
    assert all(len(n) == 36 for n in graph)
    found = set()
    uses = Counter()
    for i, adj in enumerate(graph):
        for j in adj:
            if j <= i:
                continue
            both = adj & graph[j]
            for k in both:
                if k <= j:
                    continue
                for l in both & graph[k]:
                    if l > k:
                        ids = (i, j, k, l)
                        code = tuple(sorted(b for v in ids for b in partitions[v]))
                        assert code not in found and len(set(code)) == 12
                        found.add(code)
                        uses.update(ids)
    assert len(uses) == 280 and set(uses.values()) == {12}
    print('GS16 constraints alone give 280 partitions, 12 completions per partition and', len(found), 'full cells.')
    return found


def plane_match():
    lines = plane_picture()
    full = complete_cells()
    orbit = Counter(tuple(sorted(p[i] | p[j] | p[k] for i, j, k in lines))
                    for p in permutations(1 << j for j in range(9)))
    assert set(orbit) == full
    t = ATLAS['steiner']
    assert system(json.loads(t['one_system'])) in full
    assert len(full) == t['labelled_systems'] == 840 and t['unique']
    assert set(orbit.values()) == {ATLAS['plane']['symmetries']} == {t['symmetries_of_one']} == {432}
    q = ATLAS['q_check']
    assert (q['points_gaussian'], q['lines_gaussian'], q['symmetries_from_q_factorial']) == (9, 12, 432)
    assert len(full)*432 == factorial(9)
    # Test every induced third-point table against the Stop 58 verdict.
    for code in full:
        m = [[i if i == j else -1 for i in range(9)] for j in range(9)]
        for word in code:
            for a, b, c in permutations(points(word)):
                assert m[a][b] == -1
                m[a][b] = c
        assert all(sorted(row) == list(range(9)) for row in m)
        assert all(sorted(col) == list(range(9)) for col in zip(*m))
    assert ATLAS['quasigroups']['all_latin'] and ATLAS['quasigroups']['steiner_quasigroups'] == len(full)
    print('All 362,880 point permutations give exactly those 840 systems, 432 times each.')
    print('All 840 third-point tables are Latin, agreeing with Stops 5, 6 and 58.')


def graph(name):
    return {tuple(sorted(e)) for e in ATLAS['graphs'][name]['edges']}


def check_graph(edges, name, n):
    ref = ATLAS['graphs'][name]
    assert n == ref['vertices'] and edges == graph(name) and len(edges) == len(ref['edges'])


def compare_block(values, name):
    # Fixed parity means opposite vertices are complementary in length 4.
    vertices = sorted(set(values))
    found = {(i, j) for i, j in combinations(range(len(vertices)), 2)
             if (vertices[i] ^ vertices[j]).bit_count() == 2}
    expected = graph(name)
    if name == '16-cell':
        # Align the four complementary pairs with the Atlas antipodes.
        a = sorted(set(combinations(range(8), 2)) - found)
        b = sorted(set(combinations(range(8), 2)) - expected)
        assert len(a) == len(b) == 4
        renaming = dict(zip(sum(a, ()), sum(b, ())))
        assert len(set(renaming.values())) == len(renaming) == 8
        found = {tuple(sorted((renaming[i], renaming[j]))) for i, j in found}
    check_graph(found, name, len(vertices))


def aligned(matching):
    # Unit bit indices 0,1 are A. Indices 2,3 are B and 4,5 are C.
    (a, b), (aa, c), (bb, cc) = sorted(matching, key=lambda e: (e[0]//2, e[1]//2))
    assert (a ^ aa, b ^ bb, c ^ cc) == (1, 1, 1)
    assert a < 2 and 2 <= b < 4 and 4 <= c < 6
    return 4*a + 2*(b-2) + (c-4)



def working_list():
    primes = read('primes.csv')
    entries = read('words.csv')
    assert [(int(r['mask']), int(r['unit'])) for r in entries] == [divmod(i, 3) for i in range(1536)]
    unit = [i for i, r in enumerate(primes) if r['kind'] == 'unit']
    common = [i for i, r in enumerate(primes) if r['kind'] == 'common']
    assert [i+1 for i in unit] == [12, 13, 14, 15, 16, 18]
    assert [i+1 for i in common] == list(range(1, 12)) + [17]
    words = [r['answers'] for r in entries]
    assert all(len(s) == 18 and set(s) <= set('01') for s in words)
    supports = [tuple(j for j, i in enumerate(unit) if s[i] == '1') for s in words]
    edge_counts = Counter(supports)
    oct_map = (0, 5, 1, 4, 2, 3)
    edges = {tuple(sorted((oct_map[x], oct_map[y]))) for x, y in edge_counts}
    check_graph(edges, 'octahedron', 6)
    assert set(edge_counts.values()) == {128}
    print('Octahedron. All 12 Atlas edges, 128 uses per edge, with three opposite pairs absent.')
    emit('unit-edges.csv', 'position1 position2 prime1 prime2 atlas_vertex1 atlas_vertex2 frequency',
         ([unit[i]+1, unit[j]+1, primes[unit[i]]['prime'], primes[unit[j]]['prime'],
           oct_map[i], oct_map[j], edge_counts[i, j]] for i, j in sorted(edge_counts)))
    match = {}
    common_masks = []
    cubes = []
    for start in range(0, 1536, 3):
        triple = words[start:start+3]
        strings = {''.join(s[i] for i in common) for s in triple}
        assert len(strings) == 1
        common_masks.append(int(strings.pop()[::-1], 2))
        pairs = frozenset(supports[start:start+3])
        assert sorted(i for pair in pairs for i in pair) == list(range(6))
        v = aligned(pairs)
        assert match.setdefault(v, pairs) == pairs
        cubes.append(v)
        mask = start//3
        s1, s6, s7 = (mask >> j & 1 for j in (0, 5, 6))
        assert v == 4*(1 ^ s1 ^ s7) + 2*(s6 ^ s7) + (1 ^ s7)
        assert common_masks[-1] >> 11 == s1 ^ s6 ^ s7
    assert len(set(common_masks)) == 512
    assert Counter(cubes) == Counter({k: 64 for k in range(8)})
    assert len(set(match.values())) == len(match) == 8
    cube_edges = {(i, j) for i, j in combinations(range(8), 2) if match[i] & match[j]}
    check_graph(cube_edges, 'cube', 8)
    assert all(len(match[i] & match[j]) == 1 for i, j in cube_edges)
    print('Cube. All 8 matchings, 64 triples per matching. All 12 overlap edges agree with Atlas.')
    def edge_name(e):
        return '-'.join(str(unit[i]+1) for i in e)
    emit('matchings.csv', 'corner bits pair_AB pair_AC pair_BC frequency position17',
         ([v, format(v, '03b'), *map(edge_name, sorted(match[v], key=lambda e: (e[0]//2, e[1]//2))),
           cubes.count(v), v.bit_count() % 2] for v in range(8)))
    groups = defaultdict(set)
    for z, v in zip(common_masks, cubes):
        a, b, c, control = z & 15, (z >> 4) & 15, (z >> 8) & 7, z >> 11
        assert tuple(x.bit_count() % 2 for x in (a, b, c, v)) == (1-control, control, 1-control, control)
        groups[control].add((a, b, c))
    for control, tuples in groups.items():
        coords = list(map(set, zip(*tuples)))
        assert tuples == set(product(*coords)) and len(tuples) == 256
        for col, shape in zip(coords, ('16-cell', '16-cell', 'tetrahedron')):
            compare_block(col, shape)
    print('Common positions. Each of two groups is a full 8 by 8 by 4 product of two 16-cell graphs and a tetrahedron.')
    inside = {r['b']: r for r in ATLAS['relations']}
    squares = {tuple(sorted(oct_map[x] for x in range(6) if x//2 != omit)) for omit in range(3)}
    assert inside['3d-0002']['count'] == len(squares) and tuple(inside['3d-0002']['corners']) in squares
    assert all(sum(i in sq and j in sq for i, j in edges) == 4 for sq in squares)
    tetra = [tuple(k for k in range(8) if k.bit_count() % 2 == p) for p in (0, 1)]
    assert inside['3d-0003']['count'] == len(tetra) and tuple(inside['3d-0003']['corners']) in tetra
    diagonals = set()
    for T in tetra:
        for i, j in combinations(T, 2):
            assert (i ^ j).bit_count() == 2 and match[i].isdisjoint(match[j])
            diagonals.add((i, j))
    assert int(primes[16]['prime']) == 372121
    print('Prime 372121 identifies the tetrahedron. Its bit equals the parity of sign bits 1, 6 and 7.')
    changes = defaultdict(Counter)
    nearest = Counter()
    joint = Counter()
    incidences = Counter()
    for i, j in combinations(range(512), 2):
        common_dist = (common_masks[i] ^ common_masks[j]).bit_count()
        x, y = sorted((cubes[i], cubes[j]))
        cube_dist = (x ^ y).bit_count()
        joint[common_dist, cube_dist] += 1
        if common_dist == 2:
            assert (x, y) in diagonals
            nearest[x, y] += 1
            changes[points(common_masks[i] ^ common_masks[j])][x ^ y] += 1
            incidences.update([i, j])
    assert set(nearest) == diagonals and sorted(incidences.values()) == [15]*512
    assert set(nearest.values()) == {320} and sum(nearest.values()) == 3840
    assert len(changes) == 15 and all(list(counts.values()) == [256] for counts in changes.values())
    assert Counter(next(iter(counts)) for counts in changes.values()) == Counter({3: 5, 5: 5, 6: 5})
    emit('changes.csv', 'position1 position2 corner_xor pairs_of_triples',
         ([common[x]+1, common[y]+1, format(k, '03b'), count] for (x,y), cnt in sorted(changes.items())
          for k,count in cnt.items()))
    print('All 3,840 closest pairs of common strings land on the two inscribed tetrahedra. All 12 edges occur.')
    emit('diagonals.csv', 'corner1 corner2 position17 pairs_of_triples',
         ([a, b, a.bit_count() % 2, freq] for (a, b), freq in sorted(nearest.items())))
    # Distances of the nine cross comparisons for matchings separated by
    # h cube edges. An identical unit pair contributes 0. Intersecting pairs
    # contribute 2. Disjoint pairs contribute 4.
    profiles = {}
    for a, b in product(range(8), repeat=2):
        d = (a ^ b).bit_count()
        counts = Counter(len(set(x) ^ set(y)) for x in match[a] for y in match[b])
        assert profiles.setdefault(d, counts) == counts
    geometry = Counter({4: 3*512})
    for (base, d), n in joint.items():
        for k, q in profiles[d].items():
            geometry[base+k] += q*n
    emit('separation.csv', 'common_distance cube_distance pairs_of_triples unit_d0 unit_d2 unit_d4',
         ([base, d, n, profiles[d][0], profiles[d][2], profiles[d][4]] for (base, d), n in sorted(joint.items())))
    integers = [int(s, 2) for s in words]
    direct = Counter((x ^ y).bit_count() for x, y in combinations(integers, 2))
    old = {int(r['distance']): int(r['unordered_pairs']) for r in read('distances.csv')}
    assert geometry == direct == old and sum(geometry.values()) == comb(1536, 2)
    assert min(geometry) == 4 and geometry[4] == 53760
    print('All 1,178,880 distances tallied from the geometry agree with the direct histogram and GS16.')
    print('Distance four. 1,536 within triples,', 6*joint[2, 2], 'at common distance two and',
          3*joint[4, 0]+joint[4, 1], 'at common distance four.')


if __name__ == '__main__':
    plane_match()
    working_list()
