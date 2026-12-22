"""Complete classification of projected four-element supports.
A direction is in the chart with its last sign positive. Each of the
other d-1 signs is negative exactly at the set bits of a group number.
"""
from math import comb
from itertools import combinations
from functools import lru_cache


@lru_cache(None)
def profile(a,b,c):
    bits=1 # the fixed sign supplies 000
    while a|b|c:
        bits |= 1 << ((a&1)+2*(b&1)+4*(c&1))
        a>>=1
        b>>=1
        c>>=1
    return bits


def rule(t):
    """Return 0 for impossible, 1 for unrestricted, or the index (plus one)
    of the opposite corner to the first vertex for a rectangle."""
    a,b,c,d=t
    mask=profile(a^b,a^c,a^d)
    if mask&105==105 or mask&150==150:return 1
    for i,j,k in [(1,2,3),(2,1,3),(3,1,2)]:
        if (a&t[i])==(t[j]&t[k]) and (a|t[i])==(t[j]|t[k]):
            return i+1
    return 0


def accepts(kind,values):
    if kind<=1:return bool(kind)
    return (sum(values)-2*(values[0]+values[kind-1]))%3==0


def counts(d):
    def prescribed(k):
        return sum((-1)**i*comb(k,i)*(8-i)**d for i in range(k+1))
    n=1<<(d-1)
    rect=(3**d-3*2**d+3)//6 * (1<<(d-3))
    free=(2*prescribed(4)-prescribed(8))*(1<<(d-4))//24
    return rect,free,comb(n,4)-rect-free,27*rect+81*free


if __name__=='__main__':
    print('factors,rectangles,unrestricted,impossible,four_positive_sets')
    for d in range(5,11):
        result=counts(d)
        if d<=7:
            freq=[0]*5
            for t in combinations(range(1<<(d-1)),4):
                freq[rule(t)]+=1
            assert (sum(freq[2:]),freq[1],freq[0])==result[:3]
        print(d,*result,sep=',')
