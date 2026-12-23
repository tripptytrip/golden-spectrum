"""Anonymous calibration and exact inversion of the visible low-order counts."""
from functools import lru_cache
from itertools import combinations,product
from collections import Counter
from random import Random

def prior(rows):
    return all(sum(x!=y for x,y in zip(a,b))>=3 for a,b in combinations(rows,2))

def archive(rows):
    distinct=set()
    for s in rows:
        distinct.add(s)
        for j in range(len(s)):
            distinct.add(s[:j]+str(1-int(s[j]))+s[j+1:])
    assert len(distinct)==len(rows)*(len(rows[0])+1)
    return tuple(sorted(distinct))

def sweep(rows,copies=1):
    # 0 denotes an error-free sweep, otherwise repeat each clean report 'copies' times.
    if copies==0:return tuple(sorted(rows))
    return tuple(sorted(archive(rows)+tuple(rows)*(copies-1)))

def signed(words,jj):
    return sum(1-2*(sum(w[j]=="1" for j in jj)%2) for w in words)

def reveal(obs,r,copies=1):
    # A low-order projection is equivalent to all signed sums up to that order.
    d=len(obs[0])
    view={}
    for q in range(r+1):
        den=d+copies-2*q if copies else 1
        assert den>0
        for jj in combinations(range(d),q):
            m=signed(obs,jj)
            assert m%den==0
            view[jj]=m//den
    return view

def view_of(rows,r):
    return {jj:signed(rows,jj) for q in range(r+1) for jj in combinations(range(len(rows[0])),q)}

def possible(view,d):
    """All completions using the visible signed counts alone, rows in sorted order."""
    k=view[()]
    sizes=[(k-view[j,])//2 for j in range(d)]
    checks=[[] for _ in range(d)]
    for js,m in view.items():
        if js:checks[js[-1]].append((js[:-1],(k-m)//2))
    choices={s:tuple(sum(1<<h for h in pos) for pos in combinations(range(k),s)) for s in set(sizes)}
    allmask=(1<<k)-1
    def extend(cols,eq):
        j=len(cols)
        if j==d:
            rows=tuple("".join(str((c>>i)&1) for c in cols) for i in range(k))
            if prior(rows):yield rows
            return
        tests=[]
        for js,m in checks[j]:
            if len(js)==0:continue
            a=0
            for i in js:a^=cols[i]
            tests.append((a,m))
        for x in choices[sizes[j]]:
            # Equal adjacent prefixes must stay in lexical order.
            if x & ~(x>>1) & eq:continue
            if any((a^x).bit_count()!=m for a,m in tests):continue
            next_eq=eq&~(x^(x>>1))
            if next_eq and d-j<=3:continue
            yield from extend(cols+(x,),next_eq)
    yield from extend((),allmask>>1)

def key(rows):
    """An invariant excluding isomorphic panels under arbitrary renamings and bit flips."""
    k=len(rows)
    def folded(col):return min(col.count("1"),col.count("0"))
    cols=tuple(sorted((folded(c) for c in zip(*rows))))
    D=[tuple(sorted(sum(a!=b for a,b in zip(x,y)) for y in rows)) for x in rows]
    return (k,cols,tuple(sorted(D)))

def rename(rows,rng):
    d=len(rows[0])
    indices=rng.sample(range(d),d)
    flip=rng.choices([0,1],k=d)
    return tuple(sorted("".join(str(int(w[i])^f) for i,f in zip(indices,flip)) for w in rows))

def words(xs,d):
    return tuple(sorted(format(x,"0%db"%d) for x in xs))

def random_table(rng,d,k):
    while True:
        xs=[]
        for _ in range(300):
            a=rng.randrange(1<<d)
            if all((a^b).bit_count()>=3 for b in xs):xs.append(a)
            if len(xs)==k:return words(xs,d)

def trade(blocks,tail,common):
    # Two sides have all projections on fewer than len(blocks) columns in common.
    d=sum(blocks)+tail
    out=[]
    for parity in (0,1):
        rows=["".join(str(v)*s for v,s in zip(bits,blocks))+"0"*tail
              for bits in product([0,1],repeat=len(blocks)) if sum(bits)%2==parity]
        out.append(tuple(sorted(rows+list(words(common,d)))))
    assert all(prior(rows) for rows in out)
    return tuple(out)

@lru_cache(None)
def candidates(blocks,tail):
    both=trade(blocks,tail,())
    d=sum(blocks)+tail
    xs=[int(w,2) for rows in both for w in rows]
    return tuple(i for i in range(1<<d) if all((i^x).bit_count()>=3 for x in xs))

def planted(rng,blocks,tail,count):
    values=candidates(blocks,tail)
    if not values:return None
    common=[]
    for _ in range(80):
        x=rng.choice(values)
        if all((x^y).bit_count()>=3 for y in common):common.append(x)
        if len(common)==count:
            a,b=trade(blocks,tail,tuple(common))
            return rename(a,rng)
    return None
