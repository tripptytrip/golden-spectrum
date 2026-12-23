"""Exact one-centre proof for the last pattern. Integer arithmetic throughout."""
import json
from pathlib import Path
from itertools import product, combinations
from corners import coefficients, limits, N, J, C, fixed
from design import construction
from certificate import z

def dot(row,col):
    return sum(x*y for x,y in zip(row,col,strict=True))

def radius(k,hits):
    S = sum(abs(x) for x in k)//2
    P = sum(max(0,k[j]) for j in J)
    # Centre numerators, with common denominator 2S.
    den = 2*S
    centre = [9*S]*396
    width = {j:max(0,9*S-5500*abs(k[j])) for j in J}
    for j,r in width.items():
        centre[j] = 18*S-r if k[j]>0 else r
        # Check the two endpoints of the convex quadratic for each digit.
        assert 0 <= r <= 9*S
        assert (18*S-r)**2-r*r <= 5500*9*abs(k[j])*4*S
    print('Ordinary digits',len(J),'interior centres',sum(v>0 for v in width.values()))
    for digits in sorted(hits):
        assert all(x in (4,5) for x in digits[:3])
        budget = 9*P+sum(k[j]*t for j,t in zip(C,digits))-N//3
        assert budget>=0
        squared = 3*S*S+sum(x*x for x in width.values())+5500*budget*4*S
        assert squared < 2575*den**2
        print('Case',*digits[:4],'budget/S',fixed(budget,S),'squared upper',fixed(squared,den**2))
    return centre,den

def geometry():
    root=Path('inputs')
    spec=json.loads((root/'witness.json').read_text())
    perm=spec['permutation']
    old=spec['digits']
    assert len(old)==397 and dot(old,coefficients())==N//3
    F=construction(root)
    mask=(1<<396)-1
    W=[r&mask for r in F[:396]]
    assert W[0]==mask and sorted(perm)==list(range(197))
    # Masks mark negative signs. Hm = normalized perturbed sign matrix.
    Hm=[0]+W[1:]
    H=[x^(1<<perm[i]) if i<197 else x for i,x in enumerate(Hm)]
    assert all((a^b).bit_count()==198 for a,b in combinations(H,2))
    def signs(row):
        return [1-2*((row>>j)&1) for j in range(396)]
    return list(map(signs,H)),list(map(signs,Hm)),perm,old

def separation(centre,den):
    H,Hm,perm,old=geometry()
    # Four exact refinement steps approximate the centre in sign coordinates.
    v=[t-den*d for t,d in zip(centre,old)]
    x=[0]*396
    scale=den
    for _ in range(4):
        y=[t*(scale//den) for t in v]
        for i,j in enumerate(perm):
            y[j]+=H[i][j]*x[i]
        x=[dot(row,y) for row in H]
        scale*=198
    residual=[dot(col,x)-2*t*(scale//den) for col,t in zip(zip(*Hm),v,strict=True)]
    gap=sum(r*r for r in residual)
    assert 100*gap < (2*scale)**2
    # 78 and 91 are lower bounds in the two row ranges, by the norm lemma.
    def dist(a):
        r=a%scale
        return min(r,scale-r)
    left=sum(dist(a)**2 for a in x[:197])
    right=sum(dist(a)**2 for a in x[197:])
    lower=78*left+91*right
    assert lower > 2670 * scale**2
    print('Squared residual',fixed(gap,4*scale**2,12))
    print('Squared distances to integers',fixed(left,scale**2),fixed(right,scale**2))
    print('Weighted squared lower',fixed(lower,scale**2))
    print('Every integer solution has distance greater than 51.5 - 0.1 = 51.4')
    print('Every candidate has distance less than 51. No candidate reaches 832.')

def singular(k):
    rows=sorted({z(*a) for a in product((0,1),repeat=7)})
    # Three-row minors containing the extra column of row dot products.
    # Sum absolute coefficients in the expansion along that column.
    S=sum(map(abs,k))//2
    for i,j in combinations(range(3),2):
        def area(a,b):
            return abs(a[i]*b[j]-a[j]*b[i])
        best=max(area(a,b)+area(a,c)+area(b,c) for a,b,c in combinations(rows,3))
        repeated=2*max(area(a,b) for a,b in combinations(rows,2))
        assert max(best,repeated)==12
    assert 12*S < N and S>9 and max(abs(a) for row in rows for a in row)==2
    print('Singular completions have depth at most 831 by the smaller minors.')

if __name__=='__main__':
    k=coefficients()
    _,_,_,hits=limits(k)
    separation(*radius(k,hits))
    singular(k)
