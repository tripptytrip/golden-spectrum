"""Recover the 26 old witnesses and derive the single missing prediction."""
from score import restore
from pathlib import Path
from itertools import product
import sys

def witnesses(data):
    T=restore(data,5,'early5')
    found={tuple(i%3 for i in ids):p for p,ids in T.items()
           if tuple(i//3 for i in ids)==(0,1,6,7)}
    valid={(a,b,c,(b+c-a)%3) for a,b,c in product(range(3),repeat=3)}
    assert len(found)==26 and valid-found.keys()=={(2,0,1,2)}
    return found

if __name__=='__main__':
    assert __debug__
    result=witnesses(Path(sys.argv[1]))
    new=int(Path(sys.argv[2]).read_text())
    assert new>300000000
    result[2,0,1,2]=new
    for q,p in sorted(result.items()):
        print(*q,p)
