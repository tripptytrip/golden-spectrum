"""Verify the local rule on all 40 folded squares at five factors.
The output is the witness table for one ordinary square in explore.html."""
import sys
from pathlib import Path
from itertools import combinations,product
from collections import defaultdict
from audit import load
from geometry import moves,positions


def verify(folder):
    n=16
    order=list(map(int,(folder/'key5.txt').read_text().split()))
    back={x:i for i,x in enumerate(order)}
    records=defaultdict(dict)
    primes=map(int,(folder/'four5.primes').read_text().split())
    for p,col in zip(primes,load(folder,'four5'),strict=True):
        loc=sorted(back[i] for i in positions(col))
        X=tuple(i//3 for i in loc)
        values=tuple(i%3 for i in loc)
        records[X].setdefault(values,p)
    assert min(records[3,4,9,14].values())==769
    assert min(records[3,4,9,15].values())==102061
    faces=set()
    for x in range(n):
        for i,j in combinations(moves(n),2):
            X=(x,x^i,x^j,x^i^j)
            faces.add(tuple(sorted(X)))
            samples=records[tuple(sorted(X))]
            assert len(samples)==27
            for y in samples:
                a,b,c,e=(y[sorted(X).index(t)] for t in X)
                # Crossing the reference direction negates a member label.
                if i==n-1:b,e=-b,-e
                if j==n-1:c,e=-c,-e
                assert (a+e-b-c)%3==0
    assert len(faces)==40
    # Start with a value at zero and each of the four singletons.
    # Complete an assignment using only the observed fourth corners.
    tables={}
    for z in range(1,n):
        i=z&-z
        if z==i:continue
        j=(z^i)&-(z^i)
        P=records[z^i^j,z^j,z^i,z]
        tables[z]=(i,j,{vals[:3]:vals[3] for vals in P})
        assert len(tables[z][-1])==27
    seen=set()
    for initial in product(range(3),repeat=5):
        y={t:v for t,v in zip((0,1,2,4,8),initial)}
        for z,(i,j,R) in tables.items():
            y[z]=R[y[z^i^j],y[z^j],y[z^i]]
        assert all(tuple(y[j] for j in F) in records[F] for F in faces)
        seen.add(tuple(y[j] for j in range(n)))
    assert len(seen)==243
    return records[0,1,2,3]


if __name__=='__main__':
    assert __debug__
    t=verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('data'))
    print('a,b,c,d,prime')
    for k,p in sorted(t.items()):
        print(*k,p,sep=',')
