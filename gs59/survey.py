"""Exploratory transfer test. Ten actual observations, all 256 groups.
The panel sampler receives no power or determinant target. Each panel is a
uniformly indexed pseudorandom subset, chosen without replacement within it.
"""
import sys,json
from itertools import combinations
from pathlib import Path
from collections import Counter
from hashlib import sha256
from math import comb
from hide import order
from direct import make,orbit,prime
from recover import decode

def subset(index):
    n=comb(256,9)
    x=int.from_bytes(sha256(f'panel-v1/{index}'.encode()).digest(),'big')%n
    out=[]
    for k in range(9,0,-1):
        j=out[-1]-1 if out else 255
        while comb(j,k)>x:j-=1
        out.append(j)
        x-=comb(j,k)
    assert x==0
    return tuple(sorted(out))

def data(root):
    d=9
    lines=(root/'primes9.txt').read_text().splitlines()
    qs=list(map(int,lines[0].split()))
    groups=order(d,'survey',range(256))
    tests=order(d,'extra',lines[1:])
    starts=make(qs,groups)
    answers=[]
    for line in tests:
        p,_,_=line.split()
        p=int(p)
        assert prime(p)
        lines0=orbit(p)
        row=[]
        for x in groups:
            yes=[j for j,(a,b) in enumerate(starts[x]) if (a*pow(b,-1,p)%p if b%p else p) in lines0]
            j,=yes
            row.append(str(order(9,f'extra{x}',range(3))[j]))
        answers.append(''.join(row))
    masks=[(1<<j)-1 for j in range(9)]+[1<<j for j in range(1,8)]
    ref=sorted(groups.index(x) for x in masks)
    panels=[subset(i) for i in range(10000)]
    assert len(set(panels))==len(panels)
    return dict(answers=answers,reference=ref,panels=panels),groups

def det(A):
    # Fraction-free elimination.
    n=len(A)
    q=1
    for k in range(n-1):
        s=next((i for i in range(k,n) if A[i][k]),None)
        if s is None:return 0
        A[k],A[s]=A[s],A[k]
        for i in range(k+1,n):
            for j in range(k+1,n):
                A[i][j]=(A[i][j]*A[k][k]-A[i][k]*A[k][j])//q
        q=A[k][k]
    return abs(A[-1][-1])

def minors(panel):
    # The minimum valuation over t-minors is the sum of the first t exponents.
    A=[[1-2*((x>>j)&1) for j in range(9)] for x in panel]
    def minimum(t):
        low=None
        for I in combinations(range(9),t):
            for J in combinations(range(9),t):
                v=det([[A[i][j] for j in J] for i in I])
                if v==0:continue
                if v%3:return 0
                a=0
                while v%3==0:a+=1;v//=3
                if low is None or a<low:low=a
        return low
    previous=None
    out=[]
    for t in range(9,0,-1):
        a=minimum(t)
        if a is None:continue
        if previous is not None:out.append(previous-a)
        previous=a
        if a==0:return [0]*t+list(reversed(out))
    raise AssertionError('no unit')

def main(root):
    table,groups=data(root)
    answer=decode(table)
    counts=Counter()
    deepest=-1
    for i,(ids,es) in enumerate(zip(table['panels'],answer['spectra'],strict=True)):
        panel=[groups[x] for x in ids]
        assert minors(panel)==es
        if max(es)>deepest:
            deepest=max(es)
            witness=(i,panel,es)
        counts[len(es),tuple(x for x in es if x)]+=1
    print('256 groups, 10 primes, 7680 recurrence answers,',sum(counts.values()),'panels')
    for (r,es),n in sorted(counts.items()):print('rank',r,'depths',es,'count',n)
    print('First panel attaining survey maximum',*witness)

if __name__=='__main__':main(Path(sys.argv[1]))
