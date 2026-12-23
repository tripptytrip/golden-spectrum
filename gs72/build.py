"""Create a self-contained exploration using saved observations and direct terms."""
from pathlib import Path
import json,sys
from audit import FAMILIES,GRID,initial,scalar
from single import sequence,table

data=Path('data')
def example(sub,key):
    a=json.loads((data/sub/'examples.json').read_text())[key]
    f=next(f for f in FAMILIES if f.name==a['family'])
    p=a['p']
    t=a['t']
    pred=(t[1]+t[2]-t[0])%(3*a['T'])
    x=f.start(GRID[a['face'][3]])
    a['value']=scalar(initial(f,x,a['output']=='top',p),f.a,pred+1,p)[pred]
    return a

grids=[]
for d in range(2,7):
    m,s,hits=sequence(d)
    grid=table(d)
    grids.append(dict(d=d,n=m,hits=hits,cells=[''.join(map(str,row)) for row in grid],
                      nz=sum(bool(v) for row in grid for v in row)))
examples=[example(*x) for x in [('extra','rounded'),('','GS71'),('extra','exact'),('','exact')]]
cycles=[list(map(int,line.split())) for line in (data/'cycles.txt').read_text().splitlines()]
s=Path('viewer.in').read_text()
assert s.count('@@DATA@@')==1
Path(sys.argv[1]).write_text(s.replace('@@DATA@@',json.dumps([examples,grids,cycles],separators=(',',':'))))
