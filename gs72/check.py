"""Summary checks on the census. The full replay regenerates the tables first."""
from pathlib import Path
from collections import Counter
from gs71_model import FAMILIES

def lines(path):
    return [line.split() for line in Path(path).read_text().splitlines()[1:]]

sums=Counter()
total=passed=cells=0
for row in lines('data/sweep.txt'):
    p,d,r,h,rank,closes,n,rows,m,k,errors=map(int,row)
    assert r-2==rank and (r==2)==bool(closes)==(k==0)
    assert 1<=h<d and not errors
    assert h==d-1 or (p==2 and r==2)
    assert 0<=k<=m and rows>=n
    sums[p,d]+=n
    total+=n
    cells+=m
    passed+=n*closes
assert total==20596 and cells==11520436 and passed==880
for p,bound in [(2,6),(3,4),(5,4),(7,3)]:
    for d in range(2,bound+1):
        assert sums[p,d]==p**(d-1)*(p**(d-1)-1)
print('Hankel and fourth-output ranks agree in',total,'tables covering',cells,'cells.')
print(passed,'tables give universal closure.')

cnt=Counter()
seen=set()
for sub in ['','extra']:
    for name,label,*values in lines(Path('data')/sub/'faces.txt'):
        p,T,miss,one,many,n,c,o,accept,h,distinct,dh=map(int,values)
        assert (name,p,label) not in seen
        seen.add((name,p,label))
        assert miss+one+many==256 and c+o==n<=1792 and c+h==accept
        assert 0<=dh<=min(h,distinct) and 0<=distinct<=o
        f=next(f for f in FAMILIES if f.name==name)
        if f.kind==2:assert o==0
        if sub=='extra':assert p not in (197,223) and sum(f.norm(v)%p==0 for v in range(p))==3
        elif f.kind==3 and n:assert p==223
        cnt[sub,f.kind,'n']+=n
        cnt[sub,f.kind,'closed']+=c
        cnt[sub,f.kind,'hidden']+=h
assert len(seen)==236
for sub,kind,S in [('',2,(19719,19719,0)),('',3,(16,0,3)),('extra',3,(375,16,10))]:
    assert tuple(cnt[sub,kind,x] for x in ('n','closed','hidden'))==S
    print(sub or 'first', 'degree',kind,'eligible, closed, hidden errors',*S)
