"""Synthetic reports. Question 1 is the most significant bit. No learned rules."""
from itertools import combinations

def sweep(rows,d):
    assert all(0 <= x < (1<<d) for x in rows)
    history=tuple(x^mask for x in rows for mask in [0]+[1<<i for i in range(d)])
    assert len(set(history))==len(history)
    return history

def columns(history,d):
    # Rows are anonymous. Bitsets only accelerate the server's evaluation of a sum.
    return [0]+[int(''.join(str((x>>(d-j))&1) for x in history),2) for j in range(1,d+1)]

def signed(cols,n,js):
    x=0
    for i in js:x^=cols[i]
    return n-2*x.bit_count()

def low(history,d):
    cols=columns(history,d)
    return dict(d=d,n=len(history),sums=[signed(cols,len(history),e)
                for e in combinations(range(d+1),2)])

def design(sizes,tail,extra,perm,flips):
    t=len(sizes)
    d=sum(sizes)+tail
    assert t>=3 and d>=2*t and sorted(sizes)[0]+sorted(sizes)[1]>=3
    assert sorted(perm)==list(range(d)) and 0<=flips<1<<d
    labels=[i for i,n in enumerate(sizes) for _ in range(n)]+[-1]*tail
    def rename(x):
        return flips^sum(((x>>(d-1-i))&1)<<(d-1-j) for j,i in enumerate(perm))
    rows=[[],[]]
    for v in range(1<<t):
        x=0
        for i in labels:
            x=2*x+(0 if i<0 else (v>>i)&1)
        rows[v.bit_count()%2].append(rename(x))
    for side in rows:
        side.extend(map(rename,extra))
        side.sort()
    # Only the generator and scorer use these labels.
    return d,rows,[labels[i] for i in perm]

def sample(rng,t,c):
    while True:
        sizes=[rng.choice([1,2])]+[rng.choice([2,2,2,3]) for _ in range(t-1)]
        tail=rng.randint(max(0,2*t-sum(sizes)),3)
        d=sum(sizes)+tail
        extra=[]
        for _ in range(200+10*c):
            if len(extra)==c:break
            x=rng.randrange(1<<d)
            if any((x^y).bit_count()<3 for y in extra):continue
            distance=(x&((1<<tail)-1)).bit_count()
            y=x>>tail
            for a in reversed(sizes):
                ones=(y&((1<<a)-1)).bit_count()
                distance+=min(ones,a-ones)
                y>>=a
            if distance>=3:extra.append(x)
        if len(extra)==c:
            return design(sizes,tail,extra,rng.sample(range(d),d),rng.getrandbits(d))
