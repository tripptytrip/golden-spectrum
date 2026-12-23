"""Finite binary end cases. No dependence on the GS72 census.
Each tuple gives four local linear forms by coefficient bits (low power first).
Zero omits that field. The last 0, 1 or 2 coordinates are unrestricted."""
from itertools import product
from functools import lru_cache
from pathlib import Path
import sys
POLY=(0b11,0b111,0b1011,0b1101)

def mul(x,y,q):
    z=0
    while y:
        if y&1:z^=x
        x<<=1
        if x>=(1<<(q.bit_length()-1)): x^=q
        y>>=1
    return z

def out(c,u):
    return (c&u).bit_count()%2

def cases():
    for coeff in product(range(2),range(4),range(8),range(8)):
        a=sum(c&1 for c in coeff)%2
        if not a and any(coeff):yield (*coeff,0)
        yield (*coeff,1 if a else 2)

def instance(code):
    coeff=code[:-1]
    size=code[-1]
    block=[(q,c) for q,c in zip(POLY,coeff) if c]
    d=sum(q.bit_length()-1 for q,c in block)+size
    # A 1 in a field position would prevent translation by the common identity.
    allowed=[[0]+list(range(2,1<<(q.bit_length()-1))) for q,c in block]
    labels=[]
    for word in product(*allowed):
        a=sum(out(c,x) for (q,c),x in zip(block,word))%2
        if not size and a:continue
        for u in range(2 if size==2 else 1):
            labels.append(word+((u,a) if size==2 else ((a,) if size==1 else ())))
    def pairing(x,y):
        w=sum(out(c,mul(i,j,q)) for (q,c),i,j in zip(block,x,y))
        if size==2:w+=x[-1]*y[-2]+x[-2]*y[-1]
        if size==1:w+=x[-1]*y[-1]
        return w%2
    return d-2,labels,pairing

def find(code):
    k,V,b=instance(code)
    n=len(V)
    # Compute the bit masks by summing masks of local basis rows.
    axes=[]
    for i,v in enumerate(V[0]):
        for j in range(max(x[i] for x in V).bit_length()):
            z=[0]*len(V[0])
            z[i]=1<<j
            axes.append((i,1<<j,sum(b(z,y)<<t for t,y in enumerate(V))))
    R=[]
    for x in V:
        mask=0
        for i,j,t in axes:
            if x[i]&j:mask^=t
        R.append(mask)
    @lru_cache(None)
    def visit(mask,nleft):
        if not nleft:return ()
        choices={}
        for i,r in enumerate(R):
            lost=mask&r
            if lost:choices.setdefault(lost,i)
        for lost in sorted(choices,key=int.bit_count):
            rem=mask^lost
            if rem.bit_count()<nleft:continue
            ans=visit(rem,nleft-1)
            if ans is not None:
                return ((choices[lost],(lost&-lost).bit_length()-1),)+ans
        return None
    ans=visit((1<<n)-1,k)
    visit.cache_clear()
    if ans is None:raise AssertionError((code,k,n))
    return ans

def verify(code,w):
    k,V,b=instance(code)
    assert len(w)==k
    for t,(i,j) in enumerate(w):
        assert 0<=i<len(V) and 0<=j<len(V) and b(V[i],V[j])==1
        for a,_ in w[:t]:assert b(V[a],V[j])==0

if __name__=='__main__':
    file=Path(sys.argv[1])
    if '--find' in sys.argv:
        with file.open('w') as stream:
            for code in cases():
                w=find(code)
                print(*code,*(x for pair in w for x in pair),file=stream)
    n=m=0
    for code,line in zip(cases(),file.read_text().splitlines(),strict=True):
        z=tuple(map(int,line.split()))
        assert z[:5]==code and len(z)%2
        w=list(zip(z[5::2],z[6::2]))
        verify(code,w)
        n+=1
        m=max(m,len(w))
    print(n,'binary end cases checked. Largest staircase',m)
