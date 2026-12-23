"""Scoring only. Operates on labelled examples by explicit subsets of reports."""
from functools import lru_cache
from math import log2

def examples(words):
    labels={}
    for w in words:
        for j in range(-1,len(w)):
            s=w if j<0 else w[:j]+str(1-int(w[j]))+w[j+1:]
            assert s not in labels
            labels[s]=w
    return labels

def reference(words):
    labels=examples(words)
    n=len(words[0])
    full=(1<<len(labels))-1
    indices=list(range(n))
    states=[sum(1<<i for i,v in enumerate(labels.values()) if v==w) for w in words]
    yes=[sum(1<<i for i,x in enumerate(labels) if x[j]=='1') for j in indices]
    width=n+1
    def pure(pool):
        return not pool or ((pool&-pool).bit_length()-1)//width==(pool.bit_length()-1)//width
    def options(pool,rest):
        return {j:pool.bit_count()+opt(pool&m,rest^(1<<j))+opt(pool&~m,rest^(1<<j))
                for j,m in enumerate(yes) if rest>>j&1}
    @lru_cache(None)
    def opt(pool,rest):
        if pure(pool):return 0
        return min(options(pool,rest).values())
    # Weighted entropy of the possible state after receiving the next answer.
    def xl(x):return x*log2(x) if x else 0.
    def H(pool):
        return xl(pool.bit_count())-sum(xl((p&pool).bit_count()) for p in states)
    def greedy(pool,rest):
        if pure(pool):return 0
        j=min((j for j in indices if rest>>j&1),key=lambda j:round(H(pool&yes[j])+H(pool&~yes[j]),9))
        f=rest^(1<<j)
        return pool.bit_count()+greedy(pool&yes[j],f)+greedy(pool&~yes[j],f)
    rest=(1<<n)-1
    costs=list(options(full,rest).values())
    ans=greedy(full,rest)
    opt.cache_clear()
    return costs,ans
