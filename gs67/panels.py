"""GS66. Vary the gap and the multiplier on a common 401-switch scaffold.
Signs are stored as bits, one at a negative entry. Indices of weights start at 1.
"""
from doubling import make, signs

BASES = (2,3,5,7,11)
STEPS = 10
ORDER = 401
# Each has complete digit sums, contains 7 on the fixed side, and separates
# the 15 original balanced columns even after projecting to the fixed side.
FREE = {
    1: (1,2,4,8,10,11,15,16),
    2: (1,2,4,8,10,11,14,16),
    3: (1,2,4,8,10,11,14,15),
    4: (1,2,3,4,11,13,14,16),
    5: (1,2,3,4,11,13,14,15),
}


def mask(indices):
    return sum(1<<j for j in indices)


def frame():
    # Start with one external position. Each new position is the negative
    # sum of a subset of earlier ones. A row is added for each equation.
    supports = []
    k = [1]
    control = {}

    def append(old):
        j = len(k)
        assert len(set(old)) == len(old) and all(0 <= t < j for t in old)
        k.append(-sum(k[t] for t in old))
        supports.append((*old,j))
        return j

    for b in BASES:
        p = 0
        control[b] = []
        for i in range(STEPS):
            neg = [append((p,)) for _ in range(b-1)]
            change = append(neg)
            opposite = append((p,change))
            p = append((opposite,))
            assert k[p] == b**(i+1) and k[change] == (b-1)*b**i
            control[b].append(change)
    assert len(k) == 1 + STEPS*sum(b+2 for b in BASES)
    while len(k) < ORDER - 15:
        append(())
    assert len(k)==ORDER-15
    for j,row in enumerate(supports,1):
        assert max(row)==j and sum(k[t] for t in row)==0
    return supports,k,control


def root(g):
    h = make(16)
    G = FREE[g]
    F = set(range(1,17))-set(G)
    assert 7 in F and min(F)>=g and sum(G)==68-g and len(F)==8
    assert all(j<=sum(G[:i])+1 for i,j in enumerate(G))
    projected = {frozenset(c & F if 7 in c else F-c) for c in h.columns}
    assert len(projected)==15 and frozenset(F) not in projected
    # A balanced column positive on row 7 and negative at rows 1 through 5.
    plus = {7,8,10,12,15,16}
    assert sum(plus)==68 and g not in plus
    supports,k,control = frame()
    rows = []
    for i,r in enumerate(signs(h),1):
        value = mask(j for j,t in enumerate(r) if t<0)
        value |= int(i in G)<<15
        if i not in plus:
            value |= ((1<<(len(k)-1))-1)<<16
        rows.append(value)
    assert rows[6] >> 15 == 0
    rows.extend(rows[6] ^ (mask(s)<<15) for s in supports)
    assert len(rows)==ORDER
    return rows,k,control


def panels():
    for g in FREE:
        base,k,control = root(g)
        for b in BASES:
            rows = base[:]
            weighted = [sum(i*(1-2*((r>>j)&1)) for i,r in enumerate(rows[:16],1))
                        for j in range(ORDER)]
            assert weighted[:16]==[0]*15+[2*g] and not any(weighted[16:])
            for e in range(STEPS+1):
                assert sum(a*v for a,v in zip(weighted[15:],k,strict=True))==2*g*b**e
                if e or b==BASES[0]:
                    yield g,b if e else 1,e,tuple(rows)
                if e<STEPS:
                    j=15+control[b][e]
                    assert rows[g-1] & (1<<j) and weighted[j]==0
                    rows[g-1] ^= 1<<j
                    weighted[j] = sum(i*(1-2*((r>>j)&1)) for i,r in enumerate(rows[:16],1))
                    assert weighted[j]==2*g


def experiments(report=True):
    union,distinct = set(),set()
    order = ORDER
    length = 0
    for g,b,e,rows in panels():
        key = frozenset(r if r>>(order-1)==0 else r^((1<<order)-1) for r in rows)
        assert len(key)==order
        union.update(key)
        distinct.add(key)
        length += 1
    assert len(distinct)==length==len(FREE)*(1+STEPS*len(BASES))
    if report:
        print("Weights 16, original columns 15, panel order",ORDER)
        print("Complete gaps",*FREE,"multipliers",*BASES,"steps per path",STEPS)
        print("Distinct panels",length,"single sign changes",length-len(FREE))
        print("Distinct groups before adding references",len(union))
        for g in FREE:
            print("Gap",g,"last factors after removing the common two",
                  *(g*b**STEPS for b in BASES))
    return union


if __name__ == "__main__":
    experiments()
