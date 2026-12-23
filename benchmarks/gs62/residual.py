"""Recompute a normwise scaled residual with exact arithmetic on the returned floats."""
import csv
import os
import sys
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
from fractions import Fraction
import numpy as np
from probe import top,matrix_rows,k,index

def binary(masks):
    return np.unpackbits(np.frombuffer(b''.join(t.to_bytes(50,'little') for t in masks),
                         dtype=np.uint8),bitorder='little').reshape(-1,400)

def run(filename):
    b=np.zeros(400)
    b[index]=1
    F=np.zeros((400,400),dtype=float)
    F[:396]=binary(top)
    with open(filename,'w') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(['e','numpy','x397','relative','exact_scaled_residual','wrong_sign'])
        for e in range(780,834):
            F[396:]=binary(matrix_rows(e)[396:])
            A=F.T
            try:
                x=np.linalg.solve(A,b)
            except np.linalg.LinAlgError:
                w.writerow([e,np.__version__,'singular','','',''])
                continue
            X=[v.as_integer_ratio() for v in x]
            d=max(q for p,q in X)
            n=[p*(d//q) for p,q in X]
            # Evaluate Ax-b in units of 1/d with arbitrary-length integer accumulators.
            r=A.astype(int).astype(object)@np.asarray(n,dtype=object)
            r[index]-=d
            rho=Fraction(max(map(abs,r)),int(np.linalg.norm(A,np.inf))*max(map(abs,n))+d)
            err=abs(Fraction(n[396]*3**e,d*k[index])-1)
            w.writerow([e,np.__version__,x[396],float(err),float(rho),int(n[396]>0)])
if __name__=='__main__':
    run(sys.argv[1] if len(sys.argv)>1 else 'residual.csv')
