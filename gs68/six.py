"""Audit the new catalogue and the two different anonymous experiments.
Only blind.py receives the challenge, without the answer key.
"""
from math import gcd
from random import Random
from pathlib import Path
from blind import decode_counts,decode_loci,encode,extended,intersections,recover
from collect import N,M,TESTS,PANEL,factors
from observe import order
from recover import bits
from rank import eliminate

def sign(i,n):
    return tuple(1-2*(i>>j&1) for j in range(n))


def determinant(rows):
    rows=[list(r) for r in rows]
    d=1
    for i in range(len(rows)-1):
        k=next((j for j in range(i,len(rows)) if rows[j][i]),None)
        if k is None:return 0
        rows[i],rows[k]=rows[k],rows[i]
        a=rows[i]
        for b in rows[i+1:]:
            for j in range(i+1,len(a)):
                b[j],r=divmod(b[j]*a[i]-b[i]*a[j],d)
                assert r==0
        d=a[i]
    return abs(rows[-1][-1])


def proof(words):
    rows=factors()
    A=[t[-1] for t in rows]
    raw=[sum(a*b for a,b in zip(A,sign(i,N))) for i in range(M)]
    for j,p in enumerate(TESTS[1:]):
        h=3**j
        assert words[p]==''.join('-' if a%h else str((-a//h)%3) for a in raw)
    assert words[19]=='0'*M
    K=[i for i,a in enumerate(raw) if a%729==0]
    assert len(K)==25 and set(PANEL)<=set(K)
    assert gcd(*A,729)==1
    assert eliminate([bits(sign(i,N)) for i in PANEL],N)[0]==14
    assert determinant([sign(i,N) for i in PANEL])==729*2**14
    rng=Random(68)
    choices=[tuple(rng.sample(K,N)) for _ in range(6)]
    assert choices[-1]==PANEL and all(determinant([sign(i,N) for i in c])!=729*2**14 for c in choices[:-1])
    print("Sign panel rank 14, index 729. Common groups",len(K))
    return raw


def scramble(data,tag):
    n=len(next(iter(data.values())))
    o=order(68,tag,range(n))
    rename=[order(68,tag+'-'+str(i),[0,1,2]) for i in o]
    hidden={p:''.join('-' if w[i]=='-' else str(names[int(w[i])]) for names,i in zip(rename,o))
            for p,w in data.items()}
    return hidden,o


def adjust(full,probe,names):
    return ''.join('-' if x=='-' else str((c.index(x)-c.index(b))%3)
                   for b,x,c in zip(full,probe,names,strict=True))


def predictions(levels,got):
    """Allow one shared reversal for the nonzero correction at each level."""
    return [j for j,s in enumerate(levels) if got==s or got==s.translate(str.maketrans('12','21'))]


def six(data):
    hidden,o=scramble(data,'new')
    tests=order(68,'chain',TESTS)
    challenge=[hidden[p] for p in tests]
    counts=intersections(challenge)
    layers,sizes=decode_counts(counts,M)
    loc,groups=decode_loci(challenge)
    assert loc==layers and layers==[max(0,TESTS.index(p)-1) for p in tests]
    print('Seven shuffled prime rows. Pair totals only')
    for row in counts:
        print(*('-' if x is None else x for x in row))
    print("Recovered support sizes and final overlap",*sizes)
    assert sizes==[16384,5464,1822,608,205,60,25]
    # Different challenge. None of the seven are in the training sample.
    train=order(68,'training',set(data)-set(TESTS))
    assert len(train)==16
    example=[hidden[p] for p in train]
    parts=encode(example)
    panel=sorted(o.index(j) for j in PANEL)
    d,x,levels=extended(parts,panel)
    assert d==6
    # Only now use the known columns, withheld answers and panel construction.
    raw=proof(data)
    expected=[]
    names=[]
    for j,i in enumerate(o):
        chars=list(dict.fromkeys(row[j] for row in example))
        chars.extend(sorted(set('012')-set(chars)))
        names.append(chars)
        slope=chars.index(hidden[train[0]][j])
        u=int(data[train[0]][i])
        ref=next(p for p in train if int(data[p][i])!=u)
        slope=(chars.index(hidden[ref][j])-slope)*(int(data[ref][i])-u)%3
        expected.append(raw[i]*(1 if slope==1 else -1))
    pivot=next(i for i,a in enumerate(expected) if a%3)
    unit=x[pivot]*pow(expected[pivot],-1,729)%729
    assert unit%3 and all((u*unit-y)%729==0 for u,y in zip(expected,x))
    assert len(set(x))==729
    assert [sum(r[i]=='0' for r in levels) for i in range(M)]==groups
    print('Independent training. All 729 residues seen. Lift correct up to one unit.')
    signs=set()
    for j,p in enumerate(TESTS[1:]):
        correction=adjust(hidden[19],hidden[p],names)
        assert predictions(levels,correction)==[j]
        signs.add(1 if correction==levels[j] else -1)
        print(p,'level',j,'misses',correction.count('-'),'same',correction.count('0'),
              'changed',sum(c in '12' for c in correction))
    assert len(signs)==1
    print('Matched',len(levels)*M,'corrections and misses with one common sign for all six levels.')


def previous():
    old={int(p):w for p,_,w in (line.split() for line in Path('inputs/gs67.txt').read_text().splitlines())}
    scrambled,o=scramble(old,'old')
    training=[scrambled[p] for p in sorted(old)[:9]]
    parts=encode(training)
    names=[]
    for c in zip(*training):
        names.append(list(dict.fromkeys(c))+sorted(set('012')-set(c)))
    for d1,panel,baseline,test in [(1,[37,99,0,17,77,43,23,15],15139,412219),
                                   (2,[37,28,0,110,77,43,23,15],5551669,117753211)]:
        depth,x,levels=recover(parts,sorted(o.index(j) for j in panel))
        assert depth==d1
        response=adjust(scrambled[baseline],scrambled[test],names)
        assert predictions(levels,response)==[depth-1]
        print('GS67 recovered depth',depth,'sets',*[w.count('0') for w in levels])
        if depth==1:
            assert all((scrambled[114484429][i]!='-')==(x[i]==0) for i in range(len(o)))
        else:
            assert predictions(levels,adjust(scrambled[baseline],scrambled[8146639],names))==[0]


def controls():
    # Equal sizes and intersections do not check the chain assumption.
    x=['0000','0011','01--']
    y=['0000','0011','0-2-']
    assert intersections(x)==intersections(y) and decode_loci(x)[1]==[2,1,0,0]
    try:decode_loci(y)
    except ValueError:pass
    else:raise AssertionError
    print('Equal pair totals and hit counts for two inequivalent tables. Locus test rejects the impostor.')
    # The panel plus one further measurement already has rank eight.
    from doubling import signs,make
    from itertools import product
    sets=[]
    for negative,d in [({1,2,4,8},3),({1,8},9)]:
        rows=[s+[-1 if i in negative else 1] for i,s in enumerate(signs(make(8)),1)]
        assert determinant(rows)==2**7*d
        extra=next(i for i in range(128) if eliminate([bits(r) for r in rows+[list(sign(i,8))]],8)[0]==8)
        v=rows+[list(sign(extra,8))]
        sets.append({tuple(sum(x*y for x,y in zip(r,t))%3 for r in v) for t in product(range(3),repeat=8)})
    assert sets[0]==sets[1] and len(sets[0])==6561
    print('Two spanning nine-group tables, depths 1 and 2, identical sets of 6561 full words.')


if __name__=='__main__':
    data={int(p):w for p,w in (line.split() for line in Path('data/answers.txt').read_text().splitlines())}
    six(data)
    previous()
    controls()
