"""Direct proof using the specified binary matrices and exact integer comparisons."""
from collections import Counter
from itertools import combinations,product
from math import gcd
from pathlib import Path
from design import catalogue,special

def full_rank(rows,p):
    # Each digit is 0 or 1 before elimination. Unit pivots for p=2 and 3.
    n=len(rows)
    mat=[[(row>>i)&1 for i in range(n)] for row in rows]
    for i in range(n):
        j=next((j for j in range(i,n) if mat[j][i]),None)
        if j is None:
            return False
        mat[j],mat[i]=mat[i],mat[j]
        pivot=mat[i]
        if pivot[i]!=1:
            pivot=[(-x)%p for x in pivot]
        for j in range(i+1,n):
            row=mat[j]
            if row[i]:
                v=row[i]
                row[i:]=[(a-v*b)%p for a,b in zip(row[i:],pivot[i:])]
    return True

def z(a,b,c,v,e,f,g):
    return e-a-b+v, f-a-c+v, g-b-c+v

def det(a,b,c):
    x,y,z=a
    h,i,j=b
    u,v,w=c
    return x*(i*w-j*v)+y*(j*u-h*w)+z*(h*v-i*u)

def weights(rows):
    return tuple((-1)**i * det(*(rows[:i]+rows[i+1:])) for i in range(4))

def corner(x):
    return tuple((x>>j)&1 for j in special)

def distance(panel):
    return min(min(h,401-h) for h in ((a^b).bit_count() for a,b in combinations(panel,2)))

def cofactor(top,k):
    assert len(k)==397 and len(top)==396 and gcd(*k)==1
    assert all(sum(a for j,a in enumerate(k) if (row>>j)&1)==0 for row in top)
    assert all(z(*corner(x))==(0,0,0) for x in top)
    # W is the first 396 columns. A basis of unit minors for B at 2 and 3.
    assert full_rank(top,2) and full_rank(top,3)
    # The cofactor multiplier has magnitude below 5 and is coprime to 6.
    assert 397**397 < (5*(abs(k[-1])<<396))**2
    print('Primitive cofactor scale verified. W has full rank modulo two and three.')

def check(root):
    samples=catalogue(root)
    k=list(map(int,(root/'cofactors.txt').read_text().splitlines()))
    fixed=samples[0][:397]
    assert len(set(fixed))==397 and fixed[0]==0
    cofactor(fixed[1:],k)
    extras=set()
    orientations=Counter()
    for e,panel in enumerate(samples):
        assert panel[:397]==fixed and len(panel)==401 and len(set(panel))==401
        lower=panel[-4:]
        extras.update(lower)
        w=weights([z(*corner(r)) for r in lower])
        orientations[w]+=1
        assert w in [(1,2,4,8),(-1,-2,-4,-8)]
        d=[sum(((r>>j)&1)<<i for i,r in enumerate(lower)) for j in range(400)]
        assert sum(a*b for a,b in zip(k,d))==3**e
        if e in (832,833):
            print('Depth',e,'digits at the seven positions',*(d[j] for j in special))
            print('Signed minors',w,'minimum folded distance',distance(panel))
    assert len(samples)==834 and len(extras)==4*834 and not extras.intersection(fixed)
    print('All',len(samples),'powers from 0 through 833 verified by dot products.')
    print('Positive orientations',orientations[1,2,4,8],'negative',orientations[-1,-2,-4,-8])
    print('Fixed groups',len(fixed),'other groups',len(extras))
    return k

def ceilings(k):
    target=3**834
    size=max(sum(max(0,x) for x in k),sum(max(0,-x) for x in k))
    assert 18*size<target<19*size and 32*size<2*target
    groups={}
    for bits in product((0,1),repeat=7):
        groups.setdefault(z(*bits),[]).append(bits)
    values=sorted(groups)
    assert len(values)==59
    # Both signs must be considered explicitly. The sum of k is nonzero.
    assert sum(k)!=0
    pos=sum(max(0,a) for j,a in enumerate(k) if j not in special)
    neg=sum(max(0,-a) for j,a in enumerate(k) if j not in special)
    mx={}
    for row,choices in groups.items():
        parts=[sum(t*k[i] for t,i in zip(bits,special[:4])) for bits in choices]
        mx[row]=(pos+max(parts),neg-min(parts))
    minors={r:det(*r) for r in combinations(values,3)}
    assert max(map(abs,minors.values()))==9
    best={}
    largest=0
    for a,b,c,d in combinations(values,4):
        w=(minors[b,c,d],-minors[a,c,d],minors[a,b,d],-minors[a,b,c])
        total=sum(map(abs,w))
        largest=max(largest,total)
        if total<19 or target%gcd(*w):
            continue
        key=tuple(sorted(map(abs,w)))
        for sign in (1,-1):
            cap=sum(abs(t)*mx[row][int(t*sign<0)] for t,row in zip(w,(a,b,c,d)))
            best[key]=max(best.get(key,0),cap)
    assert largest==32
    # Repeated residual rows have total weight at most 18. Any nonzero
    # determinant divisible by the target would have to equal it in magnitude.
    remaining={p for p,b in best.items() if b>=target}
    assert remaining=={(4,6,7,8),(6,6,6,9)} and len(best)==23
    print('Weight patterns after first bounds',len(best))
    print('Maximum absolute determinant as fraction of 3^834, truncated to six decimals')
    for p,b in sorted(best.items(), key=lambda s:-s[1]):
        n=b*10**6//target
        print(*p,' ',f'{n//10**6}.{n%10**6:06d}')
    # For deficient rank, any residual minor of size <=3 has magnitude
    # at most 12*size, by expanding in the first column when present.
    for i,j in combinations(range(3),2):
        def area(a,b):
            return abs(a[i]*b[j]-b[i]*a[j])
        assert max(area(a,b)+area(b,c)+area(a,c)
                   for a,b,c in combinations(values,3))==12
        assert 2*max(area(a,b) for a,b in combinations(values,2))<=12
    assert max(abs(x) for r in values for x in r)==2
    assert 32*size<3**835
    assert all(r**r < 4**(r-1)*9**842 for r in range(1,402))
    assert 4**400*9**841 <= 401**401
    print('The global Hadamard bound at 401 switches is 841.')
    print('At these 397 fixed groups, depth is at most 834.')
    print('For weight sum at most 18, the full rank maximum is 833.')

if __name__=='__main__':
    ceilings(check(Path('inputs')))
