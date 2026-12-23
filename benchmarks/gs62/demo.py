"""Check four output entries in an installed version of NumPy."""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
from fractions import Fraction
import sys
import numpy as np
from probe import expected,system

def run(e):
    a,b=system(e)
    A=np.asfortranarray(a,dtype=float)
    try:
        x=np.linalg.solve(A,np.array(b,dtype=float))
    except np.linalg.LinAlgError:
        print('Depth',e,'solver reported singularity')
        return
    print('Depth',e)
    if not np.isfinite(x).all():
        print('Nonfinite numerical result')
        return
    for j,ref in enumerate(expected(e),397):
        try:
            exact=f'{float(ref):.7g}'
        except OverflowError:
            exact='outside binary64 range'
        error=float(abs(Fraction(float(x[j-1]))/ref-1))
        print(f' x{j}  reference {exact:>14}  computed {x[j-1]:>14.7g}  relative error {error:.4g}')

if __name__=='__main__':
    print('NumPy',np.__version__)
    for e in list(map(int,sys.argv[1:])) or [833,810,800]:
        run(e)
