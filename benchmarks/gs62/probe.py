"""A binary linear system with four known answers. Needs only the standard library."""
from pathlib import Path
from fractions import Fraction
import sys

root=Path(__file__).resolve().parent/'inputs'
def rows(name):
    return [int(t,16) for t in (root/name).read_text().splitlines()]
top=rows('fixed.hex')
tails=rows('four.hex')
k=list(map(int,(root/'k.txt').read_text().splitlines()))
index=7
def matrix_rows(e):
    if not 0<=e<=833:
        raise ValueError('Depth must be between 0 and 833')
    return top+tails[4*e:4*e+4]
def expected(e):
    return tuple(Fraction(k[index]*j,3**e) for j in (1,2,4,8))
def system(e):
    """Return ordinary lists for A = F transpose, and b with b[7] = 1."""
    cols=matrix_rows(e)
    return [[(r>>i)&1 for r in cols] for i in range(400)],[int(j==index) for j in range(400)]
def export(e,directory):
    directory.mkdir(parents=True,exist_ok=True)
    cols=matrix_rows(e)
    def mm(name,m,n,stream):
        with (directory/name).open('x') as h:
            h.write(f'%%MatrixMarket matrix array integer general\n{m} {n}\n')
            h.writelines(str(v)+'\n' for v in stream)
    mm('A.mtx',400,400,((r>>i)&1 for r in cols for i in range(400)))
    mm('b.mtx',400,1,(int(i==index) for i in range(400)))
    with (directory/'last-four.txt').open('x') as h:
        for value in expected(e):
            print(value,file=h)
if __name__=='__main__':
    if len(sys.argv)!=3:
        sys.exit('Usage: python3 probe.py DEPTH NEW_DIRECTORY')
    export(int(sys.argv[1]),Path(sys.argv[2]))
