"""GS68. The only inputs are partitions at anonymous groups, and (for
lifting) the subset of groups under study. No primes or sign coordinates.
"""
from itertools import combinations
from recover import add, pm, val, bits
from rank import eliminate


def intersections(words):
    return [[None if i==j else sum(x==y!='-' for x,y in zip(v,w,strict=True))
             for j,w in enumerate(words)] for i,v in enumerate(words)]


def decode_counts(agreements,size):
    """Assumes two different full records and one at each partial level."""
    n = len(agreements)
    assert n>=2 and all(len(row)==n and row[i] is None for i,row in enumerate(agreements))
    weights = sorted({x for r in agreements for x in r if x is not None},reverse=True)
    if len(weights)!=n-1 or not 0<=weights[-1]<=weights[0]<size:
        raise ValueError("Not a complete strict chain")
    levels = [weights.index(max(x for x in r if x is not None)) for r in agreements]
    if sorted(levels)!=[0,*range(n-1)]:
        raise ValueError("Unexpected level multiplicities")
    for i,row in enumerate(agreements):
        for j,x in enumerate(row):
            if i!=j and x!=weights[max(levels[i],levels[j])]:
                raise ValueError("Inconsistent pair counts")
    return levels,[size,*weights]


def decode_loci(words):
    """Also use the locations of coincidences. Require the entire shape."""
    n = len(words[0])
    ls,sizes = decode_counts(intersections(words),n)
    indices = sorted(range(len(ls)),key=lambda i:ls[i])
    shells = []
    for i,c in enumerate(zip(*(words[t] for t in indices),strict=True)):
        h = sum(x!='-' for x in c)-1
        if h<1 or any(v!='-' for v in c[h+1:]):
            raise ValueError("Non-nested hits")
        if len(set(c[:h]))!=1:
            raise ValueError("Early disagreement")
        if c[h]==c[0]:
            if h!=len(c)-1:
                raise ValueError("Missing last difference")
            shells.append(h)
        else:
            shells.append(h-1)
    if [sum(x>=j for x in shells) for j in range(len(sizes))]!=sizes:
        raise ValueError("Level counts disagree")
    return ls,shells


def encode(words):
    """Retain just the equality classes, numbering in order of first occurrence."""
    cols = []
    for col in zip(*words,strict=True):
        assert '-' not in col
        names = list(dict.fromkeys(col))
        assert 2<=len(names)<=3
        cols.append(''.join(str(names.index(c)) for c in col))
    return cols


def four_rows(columns):
    # Equal signed pair sums, up to overall reversal. A common pair
    # representative suffices for all differences in each bucket.
    m = len(columns)
    seen = {}
    for i in range(m):
        for j in range(i):
            for t in (1,-1):
                u,v = add(columns[i],pm(columns[j],t))
                if not u|v:
                    raise ValueError("Repeated group")
                k = 1 if u<v else -1
                key = (u,v) if k==1 else (v,u)
                old = seen.get(key)
                if old is None:
                    seen[key] = ((i*m+j)<<2) | ((t<0)<<1) | (k<0)
                    continue
                a,b = divmod(old>>2,m)
                l = 1-2*(old&1)
                assert len({i,j,a,b})==4
                yield ((i,k),(j,k*t),(a,-l),(b,-l*(1-(old&2))))


def pack(row):
    return (sum(1<<i for i,t in row if t==1),sum(1<<i for i,t in row if t==-1))


def insert(basis,x,mask):
    a,b = x
    while (r := (a|b)&mask):
        i = (r&-r).bit_length()-1
        k = 1 if a>>i & 1 else -1
        if i not in basis:
            basis[i] = pm((a,b),k)
            return True
        a,b = add((a,b),pm(basis[i],-k))
    return False


def inspect(partitions,n):
    """Look for a spanning set of short identities."""
    m = len(partitions)
    t = len(partitions[0])
    assert all(len(c)==t and c[0]=='0' and set(c)<=set('012') for c in partitions)
    cols = [bits(map(int,c[1:])) for c in partitions]
    if eliminate(cols,t-1)[0]!=n:
        raise ValueError("No spanning full sample")
    mask = (1<<m)-1
    relations = []
    basis = {}
    if n<m:
        for row in four_rows(cols):
            if insert(basis,pack(row),mask):
                relations.append(row)
                if len(basis)==m-n:
                    break
    if len(basis)!=m-n:
        raise ValueError(f"Only {len(basis)} independent four-term rows, need {m-n}")
    return relations


def scalar(x,y):
    a,b=x
    c,d=y
    return (((a&c)|(b&d)).bit_count()-((a&d)|(b&c)).bit_count())%3


def lift(m,relations,panel,limit=1024):
    """Solve the same ternary system at each step. Return a primitive
    lift and the first exponent that cannot be exceeded."""
    assert len(relations)+len(panel)==m and len(panel)==len(set(panel))
    eq = list(relations)+[((i,1),) for i in panel]
    basis = {}
    mask = (1<<m)-1
    def append(j,row):
        a,b = pack(row)
        return insert(basis,(a|(1<<(m+j)),b),mask)
    for j,row in enumerate(eq):
        append(j,row)
    if len(basis)!=m-1:
        raise ValueError(f"Expected one direction, got {m-len(basis)}")
    free, = set(range(m))-set(basis)
    assert append(m,((free,1),))
    steps = [(i,(a>>m,b>>m),(a&mask,b&mask)) for i,(a,b) in sorted(basis.items(),reverse=True)]
    x=[0]*m
    power=1
    for e in range(limit+1):
        vals=[sum(x[i]*s for i,s in row) for row in eq]
        assert all(t%power==0 for t in vals) and (x[free]-1)%power==0
        rhs=bits([-t//power for t in vals]+[(1-x[free])//power])
        u=v=0
        for i,form,r in steps:
            y=(scalar(form,rhs)-scalar(r,(u,v)))%3
            if y==1:u|=1<<i
            if y==2:v|=1<<i
        z=[t+power*val((u,v),i) for i,t in enumerate(x)]
        if any(sum(z[i]*s for i,s in row)%(power*3) for row in eq):
            assert e>0
            return e,[t%power for t in x]
        x=z
        power*=3
    raise ValueError("No obstruction up to the requested stopping point")


def sheets(x,depth):
    # A dash denotes a miss. Nonzero entries give the adjustment to a baseline.
    out=[]
    q=1
    for j in range(depth):
        out.append(''.join('-' if t%q else str(t//q%3) for t in x))
        q*=3
    return out


def recover(partitions,panel):
    relations=inspect(partitions,len(panel))
    d,x=lift(len(partitions),relations,panel)
    return d,x,sheets(x,d)

def extended(partitions,panel,cap=512):
    """Solve on the panel and an arbitrary prefix. Expand by certified
    four-group identities. The prefix carries no reference labels."""
    m=len(partitions)
    chosen=sorted(set(panel).union(range(min(m,cap))))
    idx={g:j for j,g in enumerate(chosen)}
    d,x,_=recover([partitions[g] for g in chosen],[idx[g] for g in panel])
    mod=3**d
    cols=[bits(map(int,c[1:])) for c in partitions]
    answers=dict(zip(chosen,x))
    table={}
    for i,j in combinations(chosen,2):
        for t in (1,-1):
            u,v=add(cols[i],pm(cols[j],t))
            y=(answers[i]+t*answers[j])%mod
            for key,w in [((u,v),y),((v,u),-y%mod)]:
                if key in table:
                    assert table[key]==w
                table[key]=w
    for i,c in enumerate(cols):
        if i in answers:continue
        for j in chosen:
            for t in (1,-1):
                key=add(c,pm(cols[j],t))
                if key in table:
                    answers[i]=(table[key]-t*answers[j])%mod
                    break
            if i in answers:break
        if i not in answers:
            raise ValueError("No short extension for group "+str(i))
    y=[answers[j] for j in range(m)]
    return d,y,sheets(y,d)
