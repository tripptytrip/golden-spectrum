"""GS74 numbering. Bits are points A through M. Tests are numbered 1 through 13."""
from itertools import combinations

def bits(items):return sum(1<<i for i in items)
def indices(mask):return [i for i in range(13) if (mask>>i)&1]
def letters(mask):return ''.join(chr(65+i) for i in indices(mask))
def subsets(n):return (bits(s) for s in combinations(range(13),n))
def block(word):return bits(ord(x)-65 for x in word)
L=[block(x) for x in 'BEHM DGKM BDIJ CDEF ADHL CGHI BCKL FHJK FILM ACJM EGJL ABFG AEIK'.split()]
P=[bits(j for j,x in enumerate(L) if x>>i&1) for i in range(13)]
def separate(H):return len(set(x&H for x in P))==13
def typecounts(H):return tuple(sum((x&H).bit_count()==i for x in P) for i in range(5))
