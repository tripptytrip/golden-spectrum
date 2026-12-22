"""Generate a self-contained viewer. All observations come from the archived scan."""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parent
data = root / "data"
books = {}
for row in (data / "catalogues.txt").read_text().splitlines():
    d, _, *q = row.split()
    books[int(d)] = dict(q=list(map(int, q)), words=[], full=[0]*3)
with (data / "words.csv").open() as f:
    for r in csv.DictReader(f):
        d, code, first, *counts = map(int, r.values())
        book = books[d]
        assert len(book['words']) == code
        book['words'].append([first, *counts])
        book['full'] = [x+y for x,y in zip(book['full'], counts)]
for d,b in books.items():
    assert len(b["q"]) == d and len(b["words"]) == 3**d
    b['coverage'] = [sum(v[i] > 0 for v in b["words"]) for i in range(1,4)]
    b['last'] = max(range(3**d), key=lambda i:b["words"][i][0])
    assert b['coverage'][-1] == 3**d
squares = {}
for row in (data / 'four.txt').read_text().splitlines():
    p, *a = map(int, row.split())
    if [x//3 for x in a] == list(range(4)):
        key = ''.join(str(x%3) for x in a)
        assert key not in squares
        squares[key] = p
assert squares['2001'] == 101346499 and books[5]['words'][108][0] == 514711
template = (root / 'viewer.html.in').read_text()
payload = json.dumps([books, squares], separators=(',', ':'))
assert template.count('/*INSERT*/') == 1
(root / "explore.html").write_text(template.replace('/*INSERT*/', payload))
print('Embedded', sum(len(b['words']) for b in books.values()), 'full words and',
      len(squares), 'assignments on the first five-factor square.')
