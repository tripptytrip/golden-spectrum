"""Only this scoring stage reads the permutation, later sets and primes."""
from pathlib import Path
import json,sys
from itertools import combinations,product
from collections import defaultdict,Counter
from recover import read
from shapes import counts,rule,accepts
from cubes import LAWS


def restore(data,d,name):
    key=list(map(int,(data/f'key{d}.txt').read_text().split()))
    assert sorted(key)==list(range(3<<(d-1)))
    inverse={i:j for j,i in enumerate(key)}
    P=list(map(int,(data/(name+'.primes')).read_text().split()))
    rows=read(data/(name+'.txt'))
    assert len(rows)==len(set(rows)) and len(rows)==len(set(P))
    return {p:tuple(sorted(inverse[x] for x in row)) for p,row in zip(P,rows,strict=True)}


def verify(data,fitted):
    reports={}
    for d in [5,6,7]:
        n=1<<(d-1)
        key=list(map(int,(data/f'key{d}.txt').read_text().split()))
        truth=restore(data,d,'early'+str(d))
        late=restore(data,d,'later'+str(d))
        assert max(truth)<=300000000<min(late)<=max(late)<=350000000
        predicted=read(fitted/f'predicted{d}.txt')
        observed=read(data/f'later{d}.txt')
        assert set(predicted)==set(observed) and len(observed)==3**d
        for h in late.values():
            assert [i//3 for i in h]==list(range(n))
            u=[i%3 for i in h]
            for i in range(n):
                assert u[i]==(u[0]+sum(u[1<<j]-u[0] for j in range(d-1) if i>>j&1))%3
        rec={'withheld_patterns':len(observed)}
        for stage,bound in [('first',100000000),('early',300000000)]:
            groups=read(fitted/f'{stage}{d}.map')
            x=[key.index(t[0])//3 for t in groups]
            assert sorted(x)==list(range(n))
            assert all(key.index(i)//3==x[j] for j,g in enumerate(groups) for i in g)
            moves=[1<<k for k in range(d-1)]+[n-1]
            assert all({x[i^v] for v in moves}=={x[i]^v for v in moves} for i in range(n))
            worlds=defaultdict(list)
            for p,S in truth.items():
                if p>bound:continue
                a=tuple(i//3 for i in S)
                u=tuple(i%3 for i in S)
                assert len(set(a))==4 and accepts(rule(a),u)
                if rule(a)>1:worlds[a].append(u)
            hist=Counter()
            for a,T in worlds.items():
                poss=[t for t in LAWS if all(sum(r*s for r,s in zip(t,u))%3==t[-1] for u in T)]
                assert poss
                hist[len(poss)]+=1
            rec[stage]=dict(rectangles_observed=len(worlds),rectangles_total=counts(d)[0],
                            local_possibilities=dict(sorted(hist.items())))
        reports[d]=rec
        if d==5:
            assert truth[450811]==(2,3,20,21)
            assert len(worlds)==100 and hist[1]==100
            rec['example']={'prime':450811,'groups':[0,1,6,7],'choices':[2,0,2,0]}
    return reports


if __name__=='__main__':
    assert __debug__
    print(json.dumps(verify(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
