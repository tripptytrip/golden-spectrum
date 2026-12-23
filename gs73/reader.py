"""Only binary input. A 1 means the predicted fourth term was nonzero."""
from functools import lru_cache
from pathlib import Path
import sys

def bits(strings):
    width=len(strings[0])
    assert all(len(s)==width and not set(s)-set('01') for s in strings)
    return tuple(int(row[::-1],2) for row in strings)

def binary_rank(R):
    pivots={}
    for x in R:
        while x:
            i=x.bit_length()
            if i in pivots:x^=pivots[i]
            else:
                pivots[i]=x
                break
    return len(pivots)

def chain(strings,greedy=False):
    R=bits(strings)
    width=len(strings[0])

    @lru_cache(None)
    def visit(cols):
        # Choosing a row removes all currently visible failures.
        choices={}
        for i,mask in enumerate(R):
            delete=cols&mask
            if delete:choices.setdefault(delete,i)
        best=()
        for delete in sorted(choices,key=int.bit_count):
            i=choices[delete]
            k=(delete&-delete).bit_length()-1
            trial=((i,k),)+visit(cols^delete)
            if len(trial)>len(best):best=trial
            if greedy:break
        return best

    ans=visit((1<<width)-1)
    visit.cache_clear()
    return ans

def verify(strings,witness):
    for n,(i,j) in enumerate(witness):
        assert strings[i][j]=='1'
        assert all(strings[r][j]=='0' for r,_ in witness[:n])

def infer(rows):
    w=chain(rows)
    verify(rows,w)
    g=chain(rows,True)
    verify(rows,g)
    return len(w)+2,len(g)+2,binary_rank(bits(rows))+2,w

if __name__=='__main__':
    with Path(sys.argv[1]).open() as src,Path(sys.argv[2]).open('w') as out:
        for line in src:
            a,b,c,w=infer(line.split())
            print(a,b,c,*(v for pair in w for v in pair),file=out)
