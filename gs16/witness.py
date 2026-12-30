"""An 18-prime certificate from a split square root and 18 finite orders.
Only the standard library is used. No previous catalogue is read by default.
"""
import csv
from collections import Counter
from itertools import combinations
from math import comb, isqrt, prod
from pathlib import Path
import sys

# Each generator is u + w sqrt(5). The last sign is positive.
GEN = ((3, 2), (1, 2), (7, 2), (6, 1), (11, 4),
       (8, 1), (9, 2), (3, 4), (1, 4), (13, 4))
BASE = (11, 19, 29, 31, 41, 59, 61, 71, 79, 89)
# Test prime, square root of 5, order of (2 + sqrt(5))^4
TESTS = (
    (176489, 34551, 22061),
    (440329, 51383, 18347),
    (21929, 1649, 2741),
    (157769, 77815, 19721),
    (40361, 5553, 5045),
    (128201, 47127, 16025),
    (27409, 2943, 1142),
    (123209, 20404, 15401),
    (162889, 23012, 6787),
    (260089, 5679, 10837),
    (53609, 21290, 6701),
    (1649611, 331567, 91645),
    (4282939, 50226, 237941),
    (514711, 29371, 28595),
    (1622359, 85832, 90131),
    (3491011, 465219, 193945),
    (372121, 121643, 15505),
    (5439619, 949452, 302201),
)


def factors(n):
    for v in range(2, isqrt(n)+1):
        if n % v == 0:
            yield v
            while n % v == 0:
                n //= v
    if n > 1:
        yield n


def ratio(u, w, s, p):
    return (u + w*s) * pow(u - w*s, -1, p) % p


def column(p, s, d):
    assert list(factors(p)) == [p] and p not in BASE and s*s % p == 5
    e = 2+s
    g = pow(e, 4, p)
    assert (p-1) % d == 0 and pow(g, d, p) == 1
    assert all(pow(g, d//v, p) != 1 for v in factors(d))
    z = [ratio(u, w, s, p) for u, w in GEN]
    # Twice the three unit representatives are unnecessary. Scaling cancels.
    units = [ratio(u, w, s, p) for u, w in ((1, 0), (1, 1), (3, 1))]
    bits = []
    for m in range(512):
        r = prod(pow(x, -1, p) if (m >> i) & 1 else x for i, x in enumerate(z))
        for v in units:
            bits.append(int(pow(e*v*pow(r, 3, p), 2*d, p) == 1))
    groups = [bits[j:j+3] for j in range(0, 1536, 3)]
    kind = 'common' if all(a == b == c for a, b, c in groups) else 'unit'
    if kind == 'unit':
        assert all(sum(t) == 1 for t in groups)
    return bits, kind


def emit(name, headers, data):
    with Path(name).open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(headers.split())
        out.writerows(data)


def project_check(path, words):
    with (path/'gs15'/'catalogue.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1536
    for i, (r, word) in enumerate(zip(rows, words)):
        assert (int(r['mask']), int(r['unit'])) == divmod(i, 3)
        assert r['p18'] == word
        for t, w in [('t', 'w'), ('reflected_t', 'reflected_w')]:
            for (p, s, d), bit in zip(TESTS, word):
                q = ratio(int(r[t]), int(r[w]), s, p)
                assert (pow((2+s)*q, 2*d, p) == 1) == (bit == '1')
    print('GS15 cross-check passed for 1,536 stored words and 55,296 tests on both starts.')


def main():
    if not __debug__:
        raise RuntimeError('Run without -O')
    assert tuple(abs(u*u-5*w*w) for u, w in GEN) == BASE
    assert all(list(factors(q)) == [q] for q in BASE)
    assert len(set(p for p, s, d in TESTS)) == len(TESTS) == 18
    cols, kinds = zip(*(column(*test) for test in TESTS))
    assert kinds.count('unit') == 6
    words = [''.join(map(str, w)) for w in zip(*cols)]
    assert len(set(words)) == len(words) == 1536
    dist = Counter((x ^ y).bit_count() for x, y in combinations([int(v, 2) for v in words], 2))
    assert min(dist) == 4 and sum(dist.values()) == comb(1536, 2)
    emit('primes.csv', 'position prime root order kind',
         ((j, *test, k) for j, (test, k) in enumerate(zip(TESTS, kinds), 1)))
    emit('words.csv', 'pair mask unit answers',
         ((j+1, *divmod(j, 3), w) for j, w in enumerate(words)))
    emit('distances.csv', 'distance unordered_pairs', sorted(dist.items()))
    print('18 primes verified by trial division, square roots and exact orders.')
    print('12 common columns and 6 unit columns. All 1,536 words are different.')
    print('All 1,178,880 distances checked. Minimum', min(dist), 'attained', dist[4], 'times.')
    if len(sys.argv) == 2:
        project_check(Path(sys.argv[1]), words)


if __name__ == '__main__':
    main()
