"""Synthetic diagnostic panels. Column numbers begin at one."""
from itertools import combinations

def layout(t,split,perm=None,flip=0,kind='fork'):
    d=2*t
    assert t>=4 and (kind!='fork' or 2<=len(split)<=t-1)
    return dict(t=t,split=list(split),perm=list(perm or range(d)),flip=flip,kind=kind)

def draw(rng,t,r,kind='fork'):
    return layout(t,sorted(rng.sample(range(t-1),r)),rng.sample(range(2*t),2*t),rng.getrandbits(2*t),kind)

def systems(spec):
    """Each yield is a measurement task with two clean tables A and B."""
    t=spec['t']
    d=2*t
    def word(bits):
        return sum(bits[j]<<(d-1-i) for i,j in enumerate(spec['perm']))^spec['flip']
    if spec['kind']=='ordinary':
        sides=[[],[]]
        for x in range(1<<t):
            b=[x>>j&1 for j in range(t)]
            sides[sum(b)%2].append(word([v for q in b for v in (q,q)]))
        yield 'base',sides
        return
    # In the three endpoint slices 00, 10, 01, two carry opposite parity
    # classes which exchange between the two histories. The third is shared.
    for shared in range(3):
        other=[j for j in range(3) if j!=shared]
        for extra in (0,1):
            sides=[[],[]]
            for j,(a,b) in enumerate([(0,0),(1,0),(0,1)]):
                for v in range(1<<(t-1)):
                    bits=[a]
                    for k in range(t-1):
                        x=(v>>(t-2-k))&1
                        bits.extend([x,x^int(j==shared and k in spec['split'])])
                    bits.append(b)
                    if j==shared:
                        if v.bit_count()%2==extra:
                            for side in sides:side.append(word(bits))
                    else:
                        sides[other.index(j)^(v.bit_count()%2)].append(word(bits))
            yield str(shared)+str(extra),sides

def history(rows,d):
    h=sorted(x^mask for x in rows for mask in [0]+[1<<j for j in range(d)])
    assert len(h)==len(set(h))
    return h

def server(rows,d):
    reports=history(rows,d)
    n=len(reports)
    bits=[0]+[int(''.join(str((r>>(d-j))&1) for r in reports),2) for j in range(1,d+1)]
    def count(g):
        m=0
        for j in g:m^=bits[j]
        return n-2*m.bit_count()
    return count

def low(count,d,k):
    return dict(d=d,n=(d+1)*k,values=[count(e) for e in combinations(range(d+1),2)])

def oracle(rows,d):
    """Low measurements and one-bit triple interface, with a request log."""
    counter=server(rows,d)
    view=low(counter,d,len(rows))
    log=[]
    def read(g):
        assert len(g)==3 and tuple(sorted(set(g)))==g and 1<=g[0]<g[-1]<=d
        bit=int(counter(g)>0)
        log.append((g,bit))
        return bit
    return view,read,log
