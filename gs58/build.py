"""Build the offline viewer from the saved catalogue records."""
import sys
sys.dont_write_bytecode=True
from collections import defaultdict
from pathlib import Path
from itertools import product
import csv,json
from witnesses import neighbours

root=Path(__file__).resolve().parent
data=root/'data'
B={}
for line in (data/'factors.txt').read_text().splitlines():
    book,*f=line.split()
    B[book]=dict(factors=list(map(int,f)),full=[],stop=[{} for _ in range(16)],gaps=[])
centres={tuple(sorted(neighbours(z))):z for z in range(16)}
for line in (data/'patterns.txt').read_text().splitlines():
    b,w,p,*counts=line.split()
    if '-' not in w:
        B[b]['full'].append([int(p),w,int(counts[-1])])
    elif w.count('-')==11:
        support=tuple(i for i,u in enumerate(w) if u!='-')
        if support in centres:
            z=centres[support]
            key=''.join(w[i] for i in neighbours(z))
            assert key not in B[b]['stop'][z]
            B[b]['stop'][z][key]=[int(p),int(counts[-1])]
with (data/'blind.csv').open() as file:
    for r in csv.DictReader(file):
        B[r['book']]['gaps'].append(int(r['gap']))
recorded=0
for book in B.values():
    assert len(book['gaps'])==6 and len(book['full'])==243
    book['full'].sort()
    for z in range(16):
        covered=defaultdict(list)
        for p,w,f in book['full']:
            covered[''.join(w[i] for i in neighbours(z))].append(p)
        for u in product(range(3),repeat=5):
            key=''.join(map(str,u))
            stop=book['stop'][z].get(key)
            if (sum(u[:4])-u[4])%3==0:
                assert len(covered[key])==3 and not stop
            else:
                assert key not in covered
                if stop:
                    recorded+=stop[1]
assert recorded==8674
src=(root/'viewer.html.in').read_text()
assert src.count('/*DATA*/')==1
(root/'explore.html').write_text(src.replace('/*DATA*/',json.dumps(B,separators=(',',':'))))
print('Checked the 15,552 five-answer settings and embedded',recorded,'observed stopping events.')
