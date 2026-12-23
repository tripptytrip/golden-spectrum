"""Generate the offline picture from the anonymous first grid only."""
from pathlib import Path
import json,sys
from recover import solve
from repair import repair
from fields import field

src=Path('data/grids.txt').read_text().splitlines()[0].split()
g=solve(src)
assert (g['q'],g['k'])==(3,3)
F=field(3)
def complete(words):
    v=[tuple(x) for x in words if any(x)]
    last,=set(F.points(3))-set(v)
    return v+[last]
X=complete(g['rows']);Y=complete(g['cols'])
table=[sum((not F.dot(x,y))<<j for j,y in enumerate(Y)) for x in X]
R=[int(''.join('1' if s=='0' else '0' for s,z in zip(row,g['cols']) if any(z))[::-1],2)
   for row,x in zip(src,g['rows']) if any(x)]
q,border,missing=repair(R)
assert q==3 and [r+(((border[0]>>i)&1)<<12) for i,r in enumerate(R)]+missing==table
assert table[-1]==sum(1<<i for i in [0,1,8,9])
assert [i for i,r in enumerate(R) if r.bit_count()==3]==[0,4,8,10]
page=Path('viewer.in').read_text().replace('@@COORDS@@',json.dumps([X,Y])).replace('@@BITS@@',json.dumps(R))
Path(sys.argv[1]).write_text(page)
