"""Build a self-contained viewer. No input numbers are used by the cut search."""
from pathlib import Path
import sys,json
from reader import infer

data=[]
lines=Path('data/bits.txt').read_text().splitlines()
for n,r in [(2201,4),(25,5),(442,6)]:
    rows=lines[n-1].split()
    assert infer(rows)[0]==r
    data.append(dict(rows=rows,id=n))
words=[[0,1,2,1,0,0,5,0],[0,1,1,1,0,0,4,0]]
for word in words:
    hit=[i for i,x in enumerate(word) if not x]
    P=[''.join('1' if word[(i+j)%8] else '0' for j in hit) for i in hit]
    if len(data)==3:data.append(dict(rows=P,id=0))
    assert data[-1]['rows']==P and infer(P)[0]==4
page=Path('viewer.in').read_text().replace('@@DATA@@',json.dumps(data)).replace('@@WORDS@@',json.dumps(words))
Path(sys.argv[1]).write_text(page)
