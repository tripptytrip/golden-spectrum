"""Optional reproduction of the finite four-hit panel selection.
Read search.cpp output. Keep early tests and new pairs. At five factors
add witnesses for all assignments on the 40 folded-cube squares."""
from itertools import combinations
from pathlib import Path
import sys

def choose(stream):
    panels={5:set(),6:set()}
    seen={5:set(),6:set()}
    faces={tuple(sorted((x,x^i,x^j,x^i^j))) for x in range(16)
           for i,j in combinations([1,2,4,8,15],2)}
    squares={}
    for line in stream:
        d,p,*hit=map(int,line.split())
        if d not in panels:continue
        if d==5 and tuple(i//3 for i in hit) in faces:
            squares.setdefault(tuple(hit),p)
        if d==5 and p>25000000:continue
        pairs=set(combinations(hit,2))
        if len(panels[d])<1000 or not pairs.issubset(seen[d]):
            panels[d].add(p)
            seen[d].update(pairs)
    assert len(squares)==40*27
    panels[5].update(squares.values())
    for d,values in panels.items():
        text=''.join(str(p)+'\n' for p in sorted(values))
        (Path(sys.argv[1])/f'four{d}.txt').write_text(text)

if __name__=='__main__':choose(sys.stdin)
