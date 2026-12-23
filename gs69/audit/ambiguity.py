"""Two sign models for the same complete table on 44 observed groups."""
from itertools import combinations


def det(rows):
    a=[r[:] for r in rows]
    sign=prev=1
    for i in range(len(a)-1):
        k=next((j for j in range(i,len(a)) if a[j][i]),None)
        if k is None:return 0
        if k!=i:
            a[k],a[i]=a[i],a[k]
            sign=-sign
        for b in a[i+1:]:
            b[i+1:]=[(x*a[i][i]-b[i]*y)//prev for x,y in zip(b[i+1:],a[i][i+1:])]
        prev=a[i][i]
    return sign*a[-1][-1]


def main():
    n=7
    piv=[0,1,3,7,15,31,63]
    panel=[3,13,16,31,38,42,49]
    # The third observed column is a linear combination modulo three.
    u=[0,0,1,-1,1,-1,1]
    def value(r):
        return (sum(x*y for x,y in zip(r,u))+1)%3-1
    A={i:[1-2*(i>>j&1) for j in range(n)] for i in range(64)}
    A={i:r for i,r in A.items() if value(r)}
    B={i:r[:2]+[value(r)]+r[3:] for i,r in A.items()}
    assert len(A)==len(set(map(tuple,B.values())))==44
    assert {2,4,8,16,32}-A.keys()=={8,32}
    for i,r in A.items():
        # Each of the original 7 tests can also be read on B.
        s=B[i]
        assert all((x-y)%3==0 for x,y in zip(r,s[:2]+[s[2]+s[3]-s[4]+s[5]-s[6]]+s[3:]))
    def index(S,ids):
        return abs(det([S[i] for i in ids]))//64
    assert index(A,piv)==index(B,piv)==1
    assert (index(A,panel),index(B,panel))==(9,3)
    assert any(det([A[i][1:] for i in ids])%3 for ids in combinations(panel,6))
    # Unique coefficient of pivot k by replacing its row with a measured group.
    def largest(S):
        return max((index(S,piv[:k]+[i]+piv[k+1:]),i,k)
                   for i in A for k in range(7))
    assert largest(A)[0]==1 and largest(B)==(3,41,2)
    print('Same 44 responses per test. Panel indices 9 and 3. Largest coefficients 1 and 3.')


if __name__=='__main__':
    main()
