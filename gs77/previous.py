"""Binary diagnosis with one possible flip and a different possible gap."""
from itertools import combinations
from functools import lru_cache
from random import Random
from math import log2

LINES = "BEHM DGKM BDIJ CDEF ADHL CGHI BCKL FHJK FILM ACJM EGJL ABFG AEIK".split()
COOLER = ("110000","001100","000011")

def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit

def panel(letters,tests):
    return tuple("".join(str(int(p in LINES[j])) for j in tests) for p in letters)

PLANE = panel("ABCDEFGHIJKL",range(12))

def fingerprint(rows):
    k = len(rows)
    cols = tuple(sorted(min(c.count("0"),c.count("1")) for c in zip(*rows)))
    dist = tuple(sorted((int(a,2)^int(b,2)).bit_count() for a,b in combinations(rows,2)))
    return cols,dist

def banks():
    # Distinct fingerprints suffice to exclude duplicate training geometries.
    rng = Random(760081)
    included = set()
    train = {}
    for n,k,size in [(8,4,4),(8,5,4),(8,6,2),(9,4,4),(9,5,6),(9,6,6),(9,7,6)]:
        made = 0
        for _ in range(50000):
            rows = panel(rng.sample("ABCDEFGHIJKLM",k),rng.sample(range(13),n))
            key = fingerprint(rows)
            if key[0][0]==0 or key[1][0]<4 or key in included:continue
            included.add(key)
            train[f"train{len(train)+1:02}"] = rows
            made += 1
            if made==size:break
        assert made==size
    test = synthetic(included,762809,6,"random")
    return train,test | {"plane":PLANE,"cooler":COOLER}

def synthetic(included,seed,count,prefix):
    rng = Random(seed)
    test = {}
    for k in [6,7,8,9]:
        made = 0
        while made<count:
            words = []
            for _ in range(250):
                x = rng.randrange(1024)
                if all((x^y).bit_count()>=4 for y in words):words.append(x)
                if len(words)==k:break
            if len(words)<k:continue
            rows = tuple(f"{x:010b}" for x in words)
            key = fingerprint(rows)
            if key in included or key[0][0]==0:continue
            included.add(key)
            test[f"{prefix}{len(test)+1:02}"] = rows
            made += 1
    return test

def followup():
    train,test=banks()
    used={fingerprint(t) for t in (train|test).values()}
    return synthetic(used,768075,12,"fresh")

def mass(r,g,a,b):
    # a and b count rows with zero and one mismatch respectively.
    return a*(1+r+g*r*r)+b*(1+g*r)

def successor(s,j,h):
    u,a,b,g = s
    v = u^(1<<j)
    return ((v,a&~h,(b&~h)|(a&h),g),
            (v,a&h,(b&h)|(a&~h),g),
            (v,a,b,0) if g else (0,0,0,0))

class Bank:
    def __init__(self, rows):
        self.rows = tuple(rows)
        self.n,self.k = len(rows[0]),len(rows)
        assert fingerprint(rows)[1][0]>=4
        assert all(len(r)==self.n and set(r)<=set("01") for r in rows)
        self.words = [int(r[::-1],2) for r in rows]
        self.tests = [sum(((x>>j)&1)<<i for i,x in enumerate(self.words)) for j in range(self.n)]
        self.root = ((1<<self.n)-1,(1<<self.k)-1,0,1)

    def solve(self,collect=False):
        sampled = []
        tests = self.tests
        @lru_cache(None)
        def value(u,a,b,g):
            if (a|b).bit_count()<=1:return 0
            if collect:sampled.append((u,a,b,g))
            r = u.bit_count()
            assert r
            m = mass(r,g,a.bit_count(),b.bit_count())
            best = r*m+1
            for j in members(u):
                mask = tests[j]
                v = u^(1<<j)
                total = value(v,a&mask,(b&mask)|(a&~mask),g)
                total += value(v,a&~mask,(b&~mask)|(a&mask),g)
                if g:total += value(v,a,b,0)
                if total<best:best=total
            assert best<=m*(r-1)
            return m+best
        self.value=value
        self.states=sampled
        return value(*self.root)

    def labels(self,s):
        u,a,b,g = s
        m = mass(u.bit_count(),g,a.bit_count(),b.bit_count())
        return [(sum(self.value(*ss) for ss in successor(s,j,self.tests[j]))+m-self.value(*s))/m
                for j in members(u)]

    def clear(self):
        self.value.cache_clear()
        self.states.clear()

def entropy(a,b,r,g):
    x,y = 1+r+g*r*r,1+g*r
    m = a*x+b*y
    return log2(m)-(a*x*log2(x)+b*y*log2(y))/m if m else 0.

def statistics(s,h):
    u,A,B,g = s
    r,a,b = u.bit_count(),A.bit_count(),B.bit_count()
    left,right = sorted([((A&h).bit_count(),(B&h).bit_count()),
                         ((A&~h).bit_count(),(B&~h).bit_count())])
    m = mass(r,g,a,b)
    z,w = left
    children = [(z,w+a-z,g),(a-z,b-w+z,g)]
    if g:children.append((a,b,0))
    new_mass = [mass(r-1,f,x,y) for x,y,f in children]
    assert sum(new_mass)==m
    avg = sum(t*(x+y) for (x,y,f),t in zip(children,new_mass))/m
    stop = sum(t for (x,y,f),t in zip(children,new_mass) if x+y==1)/m
    info = entropy(a,b,r,g)-sum(t*entropy(x,y,r-1,f) for (x,y,f),t in zip(children,new_mass))/m
    fraction = (z+w)/(a+b)
    return [r/12,g,a/8,b/8,z/8,w/8,z/max(1,a),w/max(1,b),
            min(fraction,1-fraction),1-avg/(a+b),stop,info]

LOCAL = 12
def features(bank,s,details=True):
    u,A,B,g=s
    js=list(members(u))
    X=[statistics(s,bank.tests[j]) for j in js]
    if not details:return X
    # Classify pairs by the remaining distance beyond the error/gap budgets.
    hist=[0]*12
    cuts=[[0]*12 for j in js]
    active = list(members(A|B))
    pairs = len(active)*(len(active)-1)//2
    for x,y in combinations(active,2):
        diff=(bank.words[x]^bank.words[y])&u
        f=((A>>x)&1)+((A>>y)&1)
        slack=diff.bit_count()-f-g
        assert slack>=1
        k=f*4+min(3,slack-1)
        hist[k]+=1
        for j,col in zip(js,cuts):
            if diff>>j&1:col[k]+=1
    for line,cut in zip(X,cuts):
        line.extend(v/pairs for v in hist+cut)
    return X

def damaged(word,flip,gap):
    seq=list(word)
    if flip>=0:seq[flip]=str(1-int(seq[flip]))
    if gap>=0:seq[gap]="?"
    return "".join(seq)

def damage(n):
    for f in range(-1,n):
        for e in range(-1,n):
            if f!=e or f<0:yield f,e

class Follow:
    """Summarise the remaining choices on each of the three possible branches."""
    def __init__(self,bank):
        self.bank=bank
        self.cache={}

    def summary(self,s):
        if s in self.cache:return self.cache[s]
        u,A,B,g=s
        alive=A|B
        if alive.bit_count()<2:return (0.,)*6
        distinct=set()
        scores=[]
        for j in members(u):
            h=self.bank.tests[j]
            distinct.add(min(h&alive,~h&alive))
            # Store expected eliminations, immediate stops, information gain.
            scores.append(statistics(s,h)[9:])
        r=len(scores)
        elim,stop,info=zip(*scores)
        top=max(info)
        result=(top,sum(info)/r,max(elim),max(stop),len(distinct)/r,
                sum(t>=top-1e-10 for t in info)/r)
        self.cache[s]=result
        return result

    def inputs(self,s):
        X=features(self.bank,s)
        u,a,b,g=s
        total=mass(u.bit_count(),g,a.bit_count(),b.bit_count())
        for j,x in zip(members(u),X):
            result=[0.]*6
            for ss in successor(s,j,self.bank.tests[j]):
                v,A,B,G=ss
                n=mass(v.bit_count(),G,A.bit_count(),B.bit_count())
                if n:
                    for i,t in enumerate(self.summary(ss)):
                        result[i]+=n*t/total
            x.extend(result)
        return X
