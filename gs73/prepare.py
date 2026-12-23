"""Erase all values except exact zero status, collapse repeated rows and
columns, independently permute both axes, and shuffle the collection."""
from hashlib import sha256
from pathlib import Path
import sys

def order(n,tag):
    return sorted(range(n),key=lambda i:sha256(f'GS73/{tag}/{i}'.encode()).digest())

def erase(rows,tag):
    R=sorted(set(rows))
    C=sorted(set(zip(*R)))
    ii=order(len(R),tag+'/rows')
    jj=order(len(C),tag+'/columns')
    return [''.join(C[j][i] for j in jj) for i in ii]

if __name__=='__main__':
    path=Path(sys.argv[1])
    source=(path/'old').read_text().splitlines()
    key=(path/'labels').read_text().splitlines()
    assert len(source)==len(key)==20596
    with (path/'bits.txt').open('w') as out,(path/'key.txt').open('w') as labels:
        for i in order(len(key),'all'):
            print(*erase(source[i].split(),str(i)),file=out)
            print(key[i],file=labels)
