"""Single-trajectory checks. Builds only a binary word, then uses shifted masks.
The decoder scans hits up to one period and does not take an order or a prime."""
from single import sequence
from reader import chain

def compressed(w):
    n=len(w)
    assert w[0]=='0' and set(w)<={'0','1'}
    # Bit j is set exactly when column j is still present.
    live=int(w[::-1],2)^((1<<n)-1)
    failures=int(w[::-1]*2,2)
    cert=[]
    for i,x in enumerate(w):
        if live==1:break
        if x=='1':continue
        lost=live & (failures>>i)
        if not lost:continue
        j=(lost&-lost).bit_length()-1
        cert.append((i,j))
        live^=lost
    for i,(a,b) in enumerate(cert):
        assert w[a]==w[b]=='0' and w[(a+b)%n]=='1'
        assert all(w[(x+b)%n]=='0' for x,y in cert[:i])
    return cert

def rank(A,p):
    pivots={}
    for v in A:
        x=list(v)
        for i in range(len(v)):
            if x[i]==0:continue
            if i in pivots:
                x=[(a-x[i]*b)%p for a,b in zip(x,pivots[i])]
            else:
                z=pow(x[i],-1,p)
                pivots[i]=[a*z%p for a in x]
                break
    return len(pivots)

def pair():
    # Both rows are one full period. Recurrence coefficients are oldest first.
    words=[([0,1,2,1,0,0,5,0],[1,3,0,4]),([0,1,1,1,0,0,4,0],[6,3,2,2,3])]
    u='01110010'
    for s,c in words:
        for a in range(8):
            assert sum(c[i]*s[(i+a)%8] for i in range(len(c)))%7==s[(a+len(c))%8]
        assert ''.join(str(int(bool(x))) for x in s)==u
    assert all(u[i:]+u[:i]!=u for i in range(1,8))
    full=[''.join(u[(i+j)%8] for j in range(8)) for i in range(8)]
    hits=[i for i in range(8) if u[i]=='0']
    restricted=[''.join(full[i][j] for j in hits) for i in hits]
    assert len(chain(full))==4 and len(chain(restricted))==2
    print("Cycle",u,"full witness",chain(full),"restricted",restricted,"witness",chain(restricted))
    print("stretch period order hit_span fourth_rank lower_bound")
    for m in (1,2,3,4,7,12,20):
        for s,c in words:
            z=[v for a in s for v in [a]+[0]*(m-1)]
            T=len(z)
            r=m*len(c)
            M=[z[i:]+z[:i] for i in range(T)]
            H=[i for i,x in enumerate(z) if x==0]
            assert rank(M,7)==r
            assert rank([M[i] for i in H],7)==r-1
            assert rank([[M[i][j] for j in H] for i in H],7)==r-2
            # One restricted block plus m-1 full blocks, with shifts on columns.
            cert=[(m*hits[i],m*hits[j]) for i,j in chain(restricted)]
            for t in range(1,m):
                cert.extend(((i*m+t)%T,(j*m-t)%T) for i,j in chain(full))
            for k,(i,j) in enumerate(cert):
                assert i in H and j in H and M[i][j] and all(M[h][j]==0 for h,_ in cert[:k])
            assert len(cert)+2==4*m
            print(m,T,r,r-1,r-2,len(cert)+2)

def main():
    print("d period hits possible_hits inferred rows_and_columns")
    for d in range(2,14):
        n,s,_=sequence(d)
        w=''.join('1' if x else '0' for x in s[:n])
        cert=compressed(w)
        assert rank([s[i:i+d] for i in range(d)],3)==d==len(cert)+2
        print(d,n,w.count('0'),(3**(d-1)-1)//2,len(cert)+2,
              *(f"{i}/{j}" for i,j in cert))
    pair()

if __name__=='__main__':main()
