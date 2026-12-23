"""A six-term trace with a 21-step cycle, plus a split four-term comparison."""
from collections import Counter
from pathlib import Path
from itertools import product
import sys

P=269
N=21
K=13
COEFF=(-1,29,-31,32,-31,29)   # b^6, ascending
ONE=(1,0,0,0,0,0)
B=(0,1,0,0,0,0)
H=(203,56,85,99,221,162)

def add(x,y,q=1):
    return tuple((a+q*b)%P for a,b in zip(x,y,strict=True))

def mul(x,y):
    c=[0]*11
    for i,a in enumerate(x):
        for j,b in enumerate(y):c[i+j]+=a*b
    for i in range(10,5,-1):
        for j,a in enumerate(COEFF):c[i-6+j]+=c[i]*a
    return tuple(t%P for t in c[:6])

def power(x,n):
    z=ONE
    for _ in range(n):z=mul(z,x)
    return z

def trace(x):
    return sum(mul(x,power(B,i))[i] for i in range(6))%P

def normal(row):
    t=next(x for x in row if x)
    return tuple(x*pow(t,-1,P)%P for x in row)

def rank(rows):
    m=[list(r) for r in rows]
    h=0
    for col in range(len(m[0])):
        i=next((i for i in range(h,len(m)) if m[i][col]%P),None)
        if i is None:continue
        m[h],m[i]=m[i],m[h]
        for j in range(h+1,len(m)):
            a,b=m[h][col],m[j][col]
            m[j]=[(a*x-b*y)%P for x,y in zip(m[j],m[h])]
        h+=1
    return h

def verify_parameters():
    assert all(P%j for j in range(2,17))
    assert [pow(P,i,21) for i in range(1,7)]==[17,16,20,4,5,1]
    assert [pow(P,i,13) for i in range(1,4)]==[9,3,1]
    # Phi_21 vanishes. Every primitive 21st root has degree six here.
    poly=(1,-1,0,1,-1,0,1,0,-1,1,0,-1,1)
    z=(0,)*6
    for n,a in enumerate(poly):z=add(z,power(B,n),a)
    assert not any(z)
    assert power(B,N)==power(H,K)==ONE and H!=ONE
    assert len({normal(mul(power(H,i),power(B,j))) for i in range(K) for j in range(N)})==K*N
    # L is the trace of the multiplication matrix, without a selected pair.
    s=[trace(power(B,i)) for i in range(11)]
    assert rank([s[i:i+6] for i in range(6)])==6
    print('Trace initial values',*s[:6])

def basis():
    plus=add(B,power(B,20))
    minus=add(B,power(B,20),-1)
    basis=[mul(minus,power(plus,i)) for i in range(3)]
    assert rank(basis)==3
    return basis

def centres():
    for i in range(P):
        for j in range(P):yield 1,i,j
    for i in range(P):yield 0,1,i
    yield 0,0,1

def count_origins(bas):
    # Each forbidden line is a linear equation on the three coefficients of X.
    lines=[]
    for i in range(K):
        for j in range(1,11):
            z=mul(power(H,i),power(B,j))
            r=[trace(mul(z,x)) for x in bas]
            w=mul(power(H,i),power(B,N-j))
            assert all((trace(mul(w,x))+v)%P==0 for x,v in zip(bas,r))
            lines.append(normal(r))
        assert all(trace(mul(power(H,i),x))==0 for x in bas)
    dist=Counter(sum((a*x+b*y+c*z)%P==0 for a,b,c in lines) for x,y,z in centres())
    print('Distinct forbidden lines',len(set(lines)))
    print('Origin counts by number of forbidden lines through them',sorted(dist.items()))
    total=P*P+P+1
    assert len(set(lines))==len(lines)==130
    assert sum(dist.values())==total
    assert sum(k*n for k,n in dist.items())==130*(P+1)
    assert sum(k*(k-1)*n for k,n in dist.items())==130*129
    assert dist[0]>=total-130*(P+1) and dist[0]%K==0
    print('Valid projective origins',dist[0],'of',total,'distinct catalogues',dist[0]//K)

def six(dst):
    verify_parameters()
    bas=basis()
    x=add(bas[1],bas[0],2)
    print('Origin',*x)
    rows=[]
    for i in range(K):
        a=mul(x,power(H,i))
        v=[trace(mul(a,power(B,j))) for j in range(N)]
        assert v[0]==0 and all(v[1:])
        rows.append(v)
    (dst/'cycles.txt').write_text(''.join(' '.join(map(str,r))+'\n' for r in rows))
    hits={}
    for i,j in product(range(K),range(N)):
        # Direct multiplication supplies six initial terms. Only the ordinary
        # scalar recurrence supplies the rest of the two measured intervals.
        a=mul(x,mul(power(H,i),power(B,j)))
        v=[trace(mul(a,power(B,k))) for k in range(6)]
        for _ in range(2*N-6):
            v.append(sum(c*t for c,t in zip(COEFF,v[-6:]))%P)
        assert v==[rows[i][(j+n)%N] for n in range(2*N)]
        zeros=[k for k,t in enumerate(v) if not t]
        assert zeros==[(-j)%N,(-j)%N+N]
        hits[i,j]=zeros[0]
    for (i,j),(k,l) in product(hits,repeat=2):
        assert hits[(i+k)%K,(j+l)%N]==(hits[i,j]+hits[k,l])%N
    print('Rank six.',len(hits),'starts,',len(hits)**2,'anchored squares. Labels',
          *[sum(v%3==u for v in hits.values()) for u in range(3)])
    print('Example on four orbits',*[hits[g] for g in [(0,0),(1,16),(3,13),(4,8)]])
    count_origins(bas)

def split():
    # The four coordinates are ordinary root evaluations of a split quartic.
    p,z=43,9
    assert pow(z,21,p)==1 and pow(z,3,p)!=1 and pow(z,7,p)!=1
    assert len({pow(z,k,p) for k in range(4)})==4
    hits={}
    for i,j in product(range(7),range(N)):
        h=pow(z,3*i,p)
        x=(1,-1,h,-h)
        v=[sum(a*pow(z,k*(j+n),p) for k,a in enumerate(x))%p for n in range(2*N)]
        zeros=[t for t,w in enumerate(v) if w==0]
        assert zeros==[(-j)%N,(-j)%N+N]
        hits[i,j]=zeros[0]
    for (i,j),(k,l) in product(hits,repeat=2):
        assert hits[(i+k)%7,(j+l)%N]==(hits[i,j]+hits[k,l])%N
    print('Split rank four.',len(hits),'starts,',len(hits)**2,'anchored squares.')

if __name__=='__main__':
    six(Path(sys.argv[1]))
    split()
