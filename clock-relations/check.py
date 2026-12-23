"""Clock-relations supplement. Verification of known expressions only.
Run with Python 3.10+ from any directory in the full repository.
"""
import json
import os
from pathlib import Path
import sys

BASE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(BASE/'gs69'),str(BASE/'gs70')]
import relations
import source


def expressions():
    data=BASE/'gs69/data'
    table=json.loads((BASE/'gs69/inputs/anonymous.json').read_text())
    columns=table['groups']
    R=relations.extract(columns,(data/'candidates.txt').read_text(),401,False)
    piv={a.bit_length()-1:i for i,(a,b) in enumerate(R) if not b and a.bit_count()==1}
    assert len(piv)==401
    # Undo the old local name reversals once using the published catalogue.
    # No clock readings enter this alignment.
    os.chdir(BASE/'gs70')
    masks=source.groups(401)
    tests=source.order(401,'more tests',Path('inputs/primes401.txt').read_text().splitlines()[1:])
    words=[list(map(int,line.split()[2])) for line in tests]
    signs=[]
    for col,g in zip(columns,masks,strict=True):
        d=(source.known(words[col.index('1')],g)-source.known(words[0],g))%3
        assert d
        signs.append(1 if d==1 else -1)
    targets=set.union(*map(set,table['panels']))
    out={}
    for i in sorted(targets):
        terms=[(piv[k],v*signs[i]*signs[piv[k]]) for k,v in relations.entries(R[i])]
        assert 163<=len(terms)<=399 and sum(v for g,v in terms)==1
        out[i]=terms
    assert len(out)==3733
    return out,list(piv.values())


def norm(v,m):
    return min(v%m,(-v)%m)


def main():
    rules,piv=expressions()
    rows=[list(map(int,line.split())) for line in (BASE/'gs70/data/401-large-times.txt').read_text().splitlines()]
    w=[[6*t+5 for t in row[1:]] for row in rows]
    m=[6*row[0] for row in rows]
    assert len(m)==10 and all(len(z)==4533 for z in w)
    passes=[0]*len(m)
    clean=changes=0
    for i,terms in rules.items():
        limit=2*(1+len(terms))
        residual=[z[i]-sum(v*z[g] for g,v in terms) for z in w]
        assert all(norm(r,M)<=limit for r,M in zip(residual,m,strict=True))
        clean+=len(m)
        for g,v in terms:
            changes+=1
            for k,M in enumerate(m):
                if norm(residual[k]+2*v*w[k][g],M)>limit:break
                passes[k]+=1
    print('Known long equations',len(rules),'position checks passed',clean)
    print('Single sign changes on the right',changes)
    print('Survivors after each cumulative clock',*passes)
    print('Pivot positions still within twice the maximum tolerance')
    # If two fits differ just by a sign at g, then 2*w[g] must have
    # circular distance at most 4*K. This test never needs a target.
    close=set(piv)
    for k,z in enumerate(w):
        close={g for g in close if norm(2*z[g],m[k])<=4*402}
        print(k+1,m[k]//6,len(close))
    print('No new observations. No search for unknown expansions.')


if __name__=='__main__':
    main()
