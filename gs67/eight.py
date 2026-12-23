"""GS67. Exact eight-switch checks, with the GS57 catalogue and cutoff.
No numerical linear algebra. The --feed option writes inputs to direct.cpp.
"""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path
import sys
from doubling import make, signs, by_fours, wide
from observe import order, prime
from starts import starts, terms
from rank import centre, eliminate, visible
from recover import val, bits, add, pm

SEED = (1,-1,1,-1,-1,1,-1,1)
ESCAPE = 114484429
CONTROL = 921601
DEEP = (5551669,8146639,30403621,117753211)
TRIO = (15139,412219,562519)


def dot(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def mul(x,M):
    return [dot(x,col) for col in zip(*M,strict=True)]


def solve(M):
    n = len(M)
    a = [list(map(Fraction,r)) + [Fraction(i==j) for j in range(n)]
         for i,r in enumerate(M)]
    for i in range(n):
        j = next(j for j in range(i,n) if a[j][i])
        a[i], a[j] = a[j], a[i]
        a[i] = [x/a[i][i] for x in a[i]]
        for j in range(n):
            if j!=i and a[j][i]:
                a[j] = [x-a[j][i]*y for x,y in zip(a[j],a[i])]
    return [row[n:] for row in a]


def sign(m):
    return tuple(1-2*(m>>j & 1) for j in range(8))


def group(s):
    return sum(1<<i for i,x in enumerate(s) if x!=s[-1])


def panel(col):
    return [r+[x] for r,x in zip(signs(make(8)),col,strict=True)]


def matrix():
    return panel([1 if i in wide(8) else -1 for i in range(1,9)])


def extract(word,M):
    return ''.join(str(int(word[group(s)])*s[-1]%3) for s in M)


def word(v):
    return ''.join(str(dot(sign(i),v)%3) for i in range(128))


def inputs():
    with open('inputs/words.csv') as f:
        records = [r for r in csv.DictReader(f) if int(r["d"])==8]
    coeff = list(product(range(3),repeat=8))
    assert [int(r['code']) for r in records]==list(range(len(coeff)))
    assert all(int(r['at150m'])>0 for r in records)
    reps = {int(r['first']):v for r,v in zip(records,coeff,strict=True)}
    assert len(reps)==len(coeff)
    return reps, sum(int(r['at150m']) for r in records)


def train(reps):
    chosen = []
    for p in sorted(reps):
        trial = [word(reps[q]) for q in chosen+[p]]
        if eliminate(centre(trial),len(chosen))[0]==len(chosen):
            chosen.append(p)
        if len(chosen)==9:
            return chosen
    raise ValueError("Incomplete sample")


def selected():
    return sorted(set(TRIO+DEEP+(ESCAPE,CONTROL)).union(train(inputs()[0])))


def feed():
    src = [terms(z) for z in starts(8)]
    assert len(src)==len(set(src))==384
    for p in selected():
        print(p)
        for a,b in src:
            print(a%p,b%p)


def read():
    data = {}
    for line in Path("data/direct.txt").read_text().splitlines():
        p,h,t = line.split()
        assert prime(int(p)) and len(t)==128 and int(h)>0 and set(t)<=set("012-")
        data[int(p)] = t
    assert list(data)==selected()
    return data


def hidden(train_words,ids,partial):
    # Column names and member permutations are fixed across primes.
    shuffle = order(8,"67/groups",range(128))
    perm = [order(8,f"67/names/{j}",range(3)) for j in shuffle]
    cols = [i for i,j in enumerate(shuffle) if j in ids]
    def disguise(w,chosen):
        return ''.join(str(perm[i][int(w[shuffle[i]])]) for i in chosen)
    table = [disguise(w,range(128)) for w in train_words]
    challenge = disguise(partial,cols)
    predicted = infer(table,cols,challenge)
    # A second prediction includes individual members, still under scrambled names.
    answer = infer_members(table,cols,challenge)
    assert {i for i,t in enumerate(answer) if t!='-'}==predicted
    for i,t in enumerate(answer):
        actual = partial[shuffle[i]]
        assert t==('-' if actual=='-' else str(perm[i][int(actual)]))
    return {shuffle[i] for i in predicted}


def infer(table,cols,challenge):
    # The held-out prime contributes just its eight replies.
    c = centre(table)
    assert eliminate(c,8)[0]==8 and visible(c,8,cols)[0]==7
    small = [''.join(w[j] for j in cols) for w in table]
    assert eliminate(centre(small+[challenge]),9)[0]==8
    transposed = [''.join(w[j] for w in table) for j in cols]
    rows = [bits(int(w[i])-int(w[0]) for w in transposed) for i in range(1,9)]
    dim, (r,) = eliminate(rows,8,True)
    assert dim==7
    return {j for j,x in enumerate(c) if sum(val(x,i)*val(r,i) for i in range(8))%3==0}


def infer_members(table,cols,challenge):
    # Enumerate the eight nowhere-zero directions of the full difference code.
    n = len(table[0])
    basis = [bits(int(x)-int(y) for x,y in zip(w,table[0])) for w in table[1:]]
    forms = []
    for v in product((0,1,-1),repeat=8):
        if next((x for x in v if x),0)!=1:
            continue
        t = (0,0)
        for a,b in zip(v,basis):
            if a:
                t = add(t,pm(b,a))
        if (t[0]|t[1])==(1<<n)-1:
            forms.append(t)
    assert len(forms)==8
    signs = [[val(t,i) for t in forms] for i in range(n)]
    inv = solve([signs[i] for i in cols])
    diff = [int(a)-int(table[0][i]) for a,i in zip(challenge,cols,strict=True)]
    result = []
    for i,s in enumerate(signs):
        v = mul(s,inv)
        if all(t.denominator==1 for t in v):
            result.append(str((int(table[0][i])+int(dot(v,diff)))%3))
        else:
            result.append('-')
    return ''.join(result)


def deep(data,N):
    assert N==panel([-1 if i in (1,8) else 1 for i in range(1,9)])
    assert {extract(data[p],N) for p in DEEP}=={'02012000'}
    A = [int(18*r[0]) for r in solve(N)]
    assert A==[1,-3,4,-2,-2,4,-3,1]
    levels = [dot(sign(i),A)//2 for i in range(128)]
    f = data[DEEP[0]]
    observed = data[DEEP[-1]]
    assert levels[2]==3 and f[2]=='2' and observed[2]=='1'
    delta = (int(observed[2])-int(f[2]))%3
    for i,k in enumerate(levels):
        assert len({data[p][i] for p in DEEP[:-1]})==(1 if k%3==0 else 3)
        assert observed[i]==('-' if k%3 else str((int(f[i])+delta*(k//3))%3))
    assert sum(t%3==0 for t in levels)==44 and sum(t%9==0 for t in levels)==15
    assert sum(c==d for c,d in zip(observed,f))==15
    print("Index 9",*DEEP,"all 02012000. Probe group 2 gives 2 / 2 / 2 / 1.")
    print("Partial prime reaches 44 groups. It agrees with all three on 15 and differs on 29.")


def checks():
    reps,total = inputs()
    data = read()
    M = matrix()
    ids = list(map(group,M))
    assert ids==[37,99,0,17,77,43,23,15]
    assert [s[-1] for s in M]==[-1,-1,1,-1,1,1,1,-1]
    a = solve(M)
    assert [6*r[0] for r in a]==list(SEED)
    w = list(range(1,9))
    assert mul(w,M)==[0]*7+[6]
    assert all(data[p]==word(reps[p]) for p in data if p not in (ESCAPE,CONTROL,DEEP[-1]))
    print("Selected training primes",*train(reps))
    for p in (*TRIO,ESCAPE):
        y = extract(data[p],M)
        print(p, ''.join(map(str,reps[p])) if p in reps else '--------',y,
              'weighted sum mod 3',dot(w,map(int,y))%3,'groups',128-data[p].count('-'))
    assert {extract(data[p],M) for p in TRIO}=={'20011210'}
    k = {i for i in range(128) if dot(sign(i),SEED)%3==0}
    assert len(k)==43 and group(SEED)==90
    assert k=={i for i in range(128) if (i^90).bit_count() in [1,4,7]}
    for i in range(128):
        assert len({data[p][i] for p in TRIO})==(1 if i in k else 3)
    y = extract(data[ESCAPE],M)
    assert y=='01020122' and dot(w,map(int,y))%3==1
    assert hidden([data[p] for p in train(reps)],ids,data[ESCAPE])==k
    print("Blind support and member predictions from 9 full responses and 8 test answers match 128/128.")
    x = [int(6*dot(r,map(int,y))) for r in a]
    assert [dot(s,x) for s in M]==[6*int(t) for t in y]
    print("Integral lift",*x)
    for i in range(128):
        row = mul(sign(i),a)
        assert all(t.denominator==1 for t in row)==(i in k)
        want = str(int(dot(row,map(int,y)))%3) if i in k else '-'
        assert data[ESCAPE][i]==want
        assert [str(j) for j in range(3) if (6*j-dot(sign(i),x))%9==0]==([] if want=='-' else [want])
    scan = Path('data/scan.txt').read_text().splitlines()
    control,line,end = [s for s in scan if not s.startswith('Nine ')]
    cases = [panel(c) for c in product([1,-1],repeat=8) if dot(w,c)==18]
    assert len(cases)==7
    assert sum(s.startswith('Nine ') for s in scan)==24
    for record in scan:
        if not record.startswith('Nine '):
            continue
        _,j,p,h,observed = record.split()
        N = cases[int(j)]
        assert prime(int(p)) and dot(w,map(int,extract(observed,N)))%3==0
        r = [int(t[0]*18) for t in solve(N)]
        assert all((c!='-')==(dot(sign(i),r)%3==0) for i,c in enumerate(observed))
        if int(p)==DEEP[-1]:
            assert observed==data[int(p)] and j=='4'
    assert any(s.startswith(f'Nine 4 {DEEP[-1]} ') for s in scan)
    deep(data,cases[4])
    assert line.split()==[str(ESCAPE),'1060041','1',y,data[ESCAPE],'43']
    assert total==912904 and end==f'Through 150000000 full {total} partial 1 control 216'
    print("All 43 member predictions and 85 misses agree. Full count",total)
    two = panel([-1 if i in {1,2,5,8} else 1 for i in w])
    assert list(map(group,two))==[37,99,0,110,50,43,23,15]
    assert mul(w,two)==[0]*7+[4]
    assert len({tuple(dot(s,v)%3 for s in two) for v in reps.values()})==6561
    assert extract(data[CONTROL],two)==extract(data[19],two)=='00000000'
    assert control.split()==['Control',str(CONTROL),'38400',data[CONTROL]]
    inv2 = solve(two)
    assert data[CONTROL].count('-')==64
    assert all(data[CONTROL][i]==('0' if all(t.denominator==1 for t in mul(sign(i),inv2))
                                else '-') for i in range(128))
    print("Gap two has rank 8. Both 19 and",CONTROL,"give 00000000, reaching 128 and 64.")
    # Each alternative uses the same balanced H and integral gap 3.
    counts = Counter()
    triples = {}
    for col in product((1,-1),repeat=8):
        if dot(col,w)!=6:
            continue
        B = panel(col)
        inv = solve(B)
        r = [int(6*t[0])%3 for t in inv]
        assert r[-1]==1 and all(dot(s,r)%3==0 for s in B)
        assert all((sum(h*t for h,t in zip(row,r[:-1]))+c)%3==0
                   for row,c in zip(signs(make(8)),col))
        K = {i for i in range(128) if dot(sign(i),r)%3==0}
        weight = sum(bool(t) for t in r)
        assert 3*len(K)==128+(-1)**weight*2**(8-weight)
        assert eliminate([bits(sign(i)) for i in K],8)[0]==7
        tally = defaultdict(list)
        for p,v in reps.items():
            answer = tuple(dot(s,v)%3 for s in B)
            assert dot(w,answer)%3==0
            tally[answer].append(p)
        assert len(tally)==2187 and all(len(t)==3 for t in tally.values())
        for triple in tally.values():
            v = [reps[p] for p in triple]
            diffs = {tuple((a-b)%3 for a,b in zip(u,v[0])) for u in v[1:]}
            assert diffs=={tuple(r),tuple(-q%3 for q in r)}
        counts[weight,len(K)] += 1
        if B==M:
            triples = tally
    assert min(tuple(sorted(t)) for t in triples.values() if max(t)==min(map(max,triples.values())))==TRIO
    assert counts=={(5,40):1,(6,44):8,(7,42):3,(8,43):1}
    print("At fixed H and signed sum 6, (weight, agreement count) and multiplicity",sorted(counts.items()))
    unit = panel([-1 if i in {2,3,4,8} else 1 for i in w])
    assert list(map(group,unit))==[90,99,127,17,77,43,23,15]
    assert mul(w,unit)==[0]*7+[2]
    assert len({tuple(dot(s,v)%3 for s in unit) for v in reps.values()})==6561
    print("Gap one gives 6561 distinct panel words. Each gap-three panel gives 2187 triples.")
    for fn,sizes in [(by_fours,range(8,129,4)),(make,(8,16,32,64,128))]:
        for n in sizes:
            H = signs(fn(n))
            A = [*SEED[:-1]]+[0]*(n-8)+[1]
            assert [dot(s+[1 if i in wide(n) else -1],A) for i,s in enumerate(H,1)]==[6]+[0]*(n-1)
    assert sum(comb(8,h) for h in (1,4,7))==86
    print("Persistent direction checked through 128 by fours and doubling.")


if __name__=='__main__':
    feed() if '--feed' in sys.argv else checks()
