"""Decode the observed words, check supports and prepare the recurrence replay."""
from pathlib import Path
from csv import DictReader
from collections import Counter
import sys
from inputs.shapes import counts, rule, accepts

base = Path(sys.argv[1])
cuts = [10_000_000, 50_000_000, 150_000_000]
with (base/'words.csv').open() as file:
    rows = [tuple(map(int, row.values())) for row in DictReader(file)]
expected = [(d, i) for d in range(5, 9) for i in range(3**d)]
assert [(d, i) for d, i, *_ in rows] == expected

with Path(sys.argv[2]).open('w') as out:
    print('d cutoff seen possible full zero observed_percent predicted_percent other_min other_max latest_first')
    for d in range(5, 9):
        book = [r for r in rows if r[0] == d]
        for _, code, first, *freq in book:
            assert freq == sorted(freq) and min(freq) >= 0
            assert all(bool(f) == (0 < first <= cutoff) for cutoff, f in zip(cuts, freq))
            if not first:
                continue
            w = [(code // 3**(d-1-i)) % 3 for i in range(d)]
            def value(x):
                return sum((-v if x >> i & 1 else v) for i, v in enumerate(w)) % 3
            word = ''.join(('100','010','001')[value(x)] for x in range(1 << (d-1)))
            print(d, first, word, file=out)
        for j, bound in enumerate(cuts):
            f = [r[j+3] for r in book]
            latest = max(r[2] for r in book if 0 < r[2] <= bound)
            print(d, bound, sum(map(bool, f)), len(f), sum(f), f[0],
                  f'{100*f[0]/sum(f):.6f}', f'{900*len(f)/(10*len(f)-1):.6f}',
                  min(f[1:]), max(f[1:]), latest)
    seen = set()
    hist = Counter()
    for line in (base/'four.txt').read_text().splitlines():
        p, *ids = map(int, line.split())
        assert tuple(ids) not in seen and len(ids) == 4
        seen.add(tuple(ids))
        groups = tuple(x//3 for x in ids)
        assert len(set(groups)) == 4 and list(groups) == sorted(groups)
        assert 0 <= ids[0] < ids[-1] < 48 and 0 < p <= cuts[-1]
        kind = rule(groups)
        assert accepts(kind, [x%3 for x in ids])
        hist[groups] += 1
        print(5, p, ''.join(str(int(i in ids)) for i in range(48)), file=out)
    print('d=5 four-answer sets', len(seen), 'of', counts(5)[3])
    for name, k, limit in [('rectangles', 0, 27), ('unrestricted', 1, 81)]:
        h = [f for groups, f in hist.items() if int(rule(groups)==1) == k]
        assert max(h, default=0) <= limit
        print(name, 'sets', sum(h), 'supports', len(h), 'of', counts(5)[k],
              'complete', h.count(limit))
