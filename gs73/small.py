"""Hand-checkable binary witnesses. Each coordinate block is written in a
pair of local bases. Multiplication is now a dot product with possible swaps."""
from itertools import product
from functools import lru_cache
from pathlib import Path
import sys

def cases():
    # s scalar, f absent / isotropic plane / anisotropic marked line in a plane,
    # g marked isotropic three-spaces. b final unrestricted block size.
    for s,f,g in product(range(2),range(3),range(3)):
        a=(s+(f==2))%2
        if not a and (s or f or g):yield (s,f,g,0)
        yield (s,f,g,1 if a else 2)

def instance(code):
    s,f,g,b=code
    # (dimension, swap first two entries on the right, free)
    blocks=[(1,False,False)]*s+([(2,f==1,False)] if f else [])
    blocks+=[(3,True,False)]*g+([(b,b==2,True)] if b else [])
    sizes=[1<<d for d,_,_ in blocks]
    k=sum(d for d,_,_ in blocks)-2
    def good(u):
        return not any(x==1 and not free for x,(_,_,free) in zip(u,blocks))
    def pack(u,dual=False):
        label=0
        for x,(d,swap,_) in zip(u,blocks):
            if dual and swap:x=(x&~3)+((x&1)<<1)+((x&2)>>1)
            label=(label<<d)+x
        return label
    e=pack([1]*len(blocks))
    W={pack(u):pack(u,True) for u in product(*(range(z) for z in sizes))
       if good(u) and (pack(u,True)&e).bit_count()%2==0}
    return k,W

def find(code):
    k,W=instance(code)
    order=sorted(W,key=lambda x:(x.bit_count(),x))
    masks={x:sum(1<<j for j,y in enumerate(order) if (x&W[y]).bit_count()%2)
           for x in order}
    @lru_cache(None)
    def walk(mask,n):
        if not n:return ()
        for x in order:
            lost=mask&masks[x]
            if not lost:continue
            rest=mask^lost
            if rest.bit_count()<n:continue
            path=walk(rest,n-1)
            if path is not None:
                return ((x,order[(lost&-lost).bit_length()-1]),)+path
        return None
    answer=walk((1<<len(order))-1,k)
    walk.cache_clear()
    assert answer is not None
    return answer

def print_all():
    for case in cases():
        cert=find(case)
        print(''.join(map(str,case)),*(f'{x:X}/{y:X}' for x,y in cert))

def verify():
    lines=Path('data/small.txt').read_text().splitlines()
    n=diags=cells=0
    for case,line in zip(cases(),lines,strict=True):
        key,*pairs=line.split()
        assert key==''.join(map(str,case))
        k,W=instance(case)
        assert len(pairs)==k
        rows=[]
        for t in pairs:
            x,y=(int(a,16) for a in t.split('/'))
            assert x in W and y in W
            assert all((r&W[y]).bit_count()%2==0 for r in rows)
            assert (x&W[y]).bit_count()%2==1
            diags+=1
            rows.append(x)
            cells+=len(rows)
        n+=1
    print('Short list checked.',n,'cases,',diags,'pairs,',cells,'entries')

if __name__=='__main__':
    if '--find' in sys.argv:print_all()
    else:verify()
