"""Find integral group relations from equality classes.
Bits store disjoint sets of test positions with residues 1 and 2.
During elimination the high bits track combinations of observed groups.
"""
from collections import Counter
from math import isqrt
from subprocess import run


def add(x,y):
    a,b=x
    c,d=y
    return (a&~(c|d))|(c&~(a|b))|(b&d), (b&~(c|d))|(d&~(a|b))|(a&c)


def signed(z,k):
    return z if k==1 else z[::-1]


def column(s):
    return tuple(sum(1<<i for i,x in enumerate(s[1:]) if x==t) for t in '12')


def frequency(cols,screen):
    # With distinct columns up to sign, each relation produces exactly
    # three pairings. Only keep their counts per group.
    def get(index):
        i=(1+isqrt(1+4*index))//2
        j=(index-i*(i-1))//2
        assert 0<=j<i<len(cols)
        return i,j,add(cols[i],signed(cols[j],1-2*(index&1)))
    counts=[0]*len(cols)
    for line in screen.splitlines():
        u,v=map(int,line.split())
        i,j,x=get(u)
        k,l,y=get(v)
        if x==y or x==y[::-1]:
            assert len({i,j,k,l})==4
            for t in (i,j,k,l):counts[t]+=1
    assert all(v%3==0 for v in counts)
    return [v//3 for v in counts]


def reduce_vector(z,pivots,mask):
    a,b=z
    while (r:=(a|b)&mask):
        i=(r&-r).bit_length()-1
        if i not in pivots:break
        a,b=add((a,b),signed(pivots[i],-1 if a>>i&1 else 1))
    return a,b


def select(cols,counts,n,t):
    mask=(1<<t)-1
    pivots={}
    P=[]
    for j in sorted(range(len(cols)),key=lambda j:-counts[j]):
        x,y=cols[j]
        x,y=reduce_vector((x|(1<<(t+len(P))),y),pivots,mask)
        if (r:=(x|y)&mask):
            i=(r&-r).bit_length()-1
            pivots[i]=signed((x,y),1 if x>>i&1 else -1)
            P.append(j)
            if len(P)==n:break
    if len(P)!=n:raise ValueError("Insufficient rank")
    return P,pivots


def relation(z,pivots,t):
    a,b=reduce_vector(z,pivots,(1<<t)-1)
    if (a|b)&((1<<t)-1):raise ValueError("Rank exceeds panel size")
    # The tracked part is the negative of the expression for z.
    return b>>t,a>>t


def indices(x):
    while x:
        yield (x&-x).bit_length()-1
        x&=x-1


def entries(z):
    return [(i,1) for i in indices(z[0])]+[(i,-1) for i in indices(z[1])]


def certified(links,n):
    # Each link expresses one further observed group through three pivots.
    # The check is local. No link traversal or ordering is used.
    if len(links)!=n-2 or n<5:return False
    count=Counter(i for r in links for i in r)
    hubs=[i for i,d in count.items() if d==n-2]
    if len(hubs)!=1:return False
    hub=hubs[0]
    deg=[0]*n
    net=[0]*n
    for r in links:
        if len(r)!=3 or hub not in r:return False
        for i,k in r.items():
            if k not in (-1,1) or not 0<=i<n:return False
            if i!=hub:
                deg[i]+=1
                net[i]+=k*r[hub]
    return (deg.count(1)==2 and deg.count(2)==n-3 and
            all(d!=2 or u==0 for d,u in zip(deg,net)))


def extract(parts,screen,n,report=True):
    t=len(parts[0])-1
    assert all(len(c)==t+1 and c[0]=='0' and set(c)<=set('012') for c in parts)
    cols=list(map(column,parts))
    assert len({min(x,x[::-1]) for x in cols if x!=(0,0)})==len(parts)
    hist=frequency(cols,screen)
    P,base=select(cols,hist,n,t)
    rels=[relation(x,base,t) for x in cols]
    assert all(rels[j]==(1<<i,0) for i,j in enumerate(P))
    links=[dict(entries(r)) for r in rels if (r[0]|r[1]).bit_count()==3]
    if report:
        print("Four-group participation and group count",sorted(Counter(hist).items()))
        print("Independent observed groups",len(P),"short checks",len(links))
    if not certified(links,n):
        raise ValueError("No balanced-lift certificate")
    if report:
        lens=[(a|b).bit_count() for a,b in rels if (a|b).bit_count()>3]
        print("Remaining groups",len(lens),"nonzero coefficients",min(lens),"to",max(lens))
    return rels


def from_parts(parts,n,binary):
    screen=run([binary],input='\n'.join(parts)+'\n',text=True,capture_output=True,check=True)
    return extract(parts,screen.stdout,n)
