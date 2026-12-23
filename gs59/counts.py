"""Observation costs under the limiting law, and two tests on the single-panel census."""
import sys
from fractions import Fraction as Q
from pathlib import Path
from math import ceil
from decimal import Decimal as D,getcontext
from collections import Counter,defaultdict
from recover import rank_rows,bits,add,val,pm
getcontext().prec=55

def law(d,e):
    n=3**(d-1)
    q=9*n
    t=Q(0) if e is None else Q(1,q**e)
    c=(1-t)/(q-1)
    b=t/(3*q-1)
    Z=1+n*c+3*n*b
    p0,p1,p2=(1+c+b)/Z,(c+b)/Z,b/Z
    assert p0+(n-1)*p1+2*n*p2==1 and 10*p0-9*p1==9
    if e is not None:
        assert 2*n*p2==Q(2*n*(q-1),(3*q-1)*(q-1+n)*q**e-2*n)
    return p0,p1,p2

def dec(x):
    return D(x.numerator)/D(x.denominator)

def hist(counts,d):
    """MLE after allowing an arbitrary relabelling of the assignments."""
    x=sorted(counts,reverse=True)
    n=3**(d-1)
    a=x[0]
    b=sum(x[1:n])
    c=sum(x[n:])
    scores=[]
    for e in (1,2,None):
        p=law(d,e)
        if c and not p[2]:scores.append(D('-Infinity'))
        else:scores.append(sum(k*dec(q).ln() for k,q in zip((a,b,c),p) if k))
    top=max(scores)
    return c,['one','two','deficient'][scores.index(top)],[format(s-top,'.5f') for s in scores]

def point(x):
    # Unknown per-member names. All permutations here are affine.
    z=[]
    for i in range(9):
        x,v=divmod(x,3)
        z.append((v*(-1)**(i+1)+1+i*i)%3)
    return bits(z)

def fit(early,counts):
    centre=point(early[0])
    def diff(x):return add(point(x),centre[::-1])
    basis=rank_rows([diff(x) for x in early],range(9))
    if len(basis)!=8:return len(basis),'-'
    def out(x):
        z=diff(x)
        for k,row in basis.items():
            u=val(z,k)
            if u:z=add(z,pm(row,-u))
        return z!=(0,0)
    return 8,sum(c for v,c in counts.items() if out(v))

def sample():
    print('IID cost under the limiting law. Bounds for both errors at most 5 percent.')
    for d,e in [(5,1),(9,1),(9,2),(11,2),(13,3),(41,10),(401,100)]:
        p=dec(2*3**(d-1)*law(d,e)[2])
        q=dec(2*3**(d-1)*law(d,e+1)[2])
        # For huge exponents report scales, avoiding cancellation in 1-p.
        if p>D('1e-26'):
            lo=ceil(D('0.1').ln()/(1-p+q).ln())
            hi=ceil(D('0.05').ln()/(1-p).ln())
            assert D(hi)*q<D('.05')
            print(d,e,f'p={p:.10E}','necessary',lo,'sufficient',hi,'false positive bound',f'{hi*q:.6E}')
        else:print(d,e,f'p={p:.7E}','sufficient scale',f'{-D(".05").ln()/p:.7E}')
    for d,e in [(9,1),(9,2)]:
        p=dec(2*3**(d-1)*law(d,e)[2])
        print(d,e,'versus deficient, necessary',ceil(D('0.1').ln()/(1-p).ln()))
        pp=law(d,e)
        mix=dec(3**(d-1)*pp[1])/(1-p)
        risk=1000*p+3280*(1-2*mix/3)**999
        print('bound on training failure at 1000',f'{risk:.8E}')
    assert law(5,1)[2]*162==Q(2,21863)
    assert 10**47<3**100<10**48

def census(root):
    first=defaultdict(list)
    for line in (root/'first.txt').read_text().splitlines():
        b,p,x=map(int,line.split())
        first[b].append(x)
    exc=[list(map(int,r.split())) for r in (root/'escapes.txt').read_text().splitlines()]
    cnt=[[{} for j in range(3)] for b in range(3)]
    for line in (root/'single.txt').read_text().splitlines():
        b,x,p,*ns=map(int,line.split())
        for j,n in enumerate(ns):
            if n:cnt[b][j][x]=n
    print('panel cutoff eligible seen true-escapes training-rank fitted-escapes hist-excess winner log-likelihood gaps (one, two, deficient)')
    for b,s in enumerate(('one','two','deficient')):
        assert len(first[b])==1000
        for j,cut in enumerate((10**7,10**8,10**9)):
            c=cnt[b][j]
            assert all(c[x]>=n for x,n in Counter(first[b]).items())
            true=sum(k==b and p<=cut for k,p,x in exc)
            n,h=fit(first[b],c)
            total,fitname,gaps=hist(c.values(),9)
            print(s,cut,sum(c.values()),len(c),true,n,h,total,fitname,*gaps)
            if j==2:
                p=dec(2*3**8*law(9,(1,2,None)[b])[2])
                print('  expected under limiting model',f'{p*sum(c.values()):.9f}','chance of none if iid',f'{(1-p)**sum(c.values()):.9f}')

if __name__=='__main__':
    sample()
    census(Path(sys.argv[1]))
