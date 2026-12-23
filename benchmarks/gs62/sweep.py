"""Observe solver accuracy on the same binary systems. Values depend on the BLAS and CPU."""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
import csv
from decimal import Decimal,localcontext
from fractions import Fraction
import numpy as np
from scipy.linalg.lapack import dgesvx, dgesv, sgesv
from probe import top,matrix_rows,k,index

def binary(masks):
    return np.unpackbits(np.frombuffer(b''.join(t.to_bytes(50,'little') for t in masks),
                         dtype=np.uint8),bitorder='little').reshape(-1,400)

def observe():
    fields=['e','method','x397','reference','relative','wrong_sign','scaled_residual','info','rcond','in_range']
    b=np.zeros(400)
    b[index]=1
    F=np.zeros((400,400),dtype=float)
    F[:396]=binary(top)
    with open('solves.csv','w') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(fields)
        for e in range(834):
            F[396:]=binary(matrix_rows(e)[396:])
            A=F.T
            na=np.linalg.norm(A,np.inf)
            num=k[index]
            den=3**e
            ref=Fraction(num,den)
            with localcontext() as ctx:
                ctx.prec=20
                exact=str(Decimal(num)/Decimal(den))
            def log(method,x,info=0,rcond=None):
                limit=int(np.finfo(np.float32 if method=='sgesv' else np.float64).max)
                valid=info in (0,401) and x is not None and np.isfinite(x).all()
                if valid:
                    x=x.flatten().astype(float)
                    value=float(x[396])
                    err=float(abs(Fraction(value)/ref-1))
                    wrong=int(value*(1 if num>0 else -1)<0)
                    r=np.linalg.norm(A@x-b,np.inf)/(na*np.linalg.norm(x,np.inf)+1)
                else:
                    value=err=wrong=r=''
                w.writerow([e,method,value,exact,err,wrong,r,info,rcond,int(abs(num)<=limit*den)])
            try:
                x=np.linalg.solve(A,b)
            except np.linalg.LinAlgError:
                log('numpy',None,-1)
            else:
                log('numpy',x)
            for code,fun in [('dgesv',dgesv),('sgesv',sgesv)]:
                lu,piv,x,info=fun(A,b[:,None])
                log(code,x,info)
            res=dgesvx(A,b[:,None],fact='N')
            log('dgesvx',res[7],res[-1],res[8])
    print('Measured 834 depths on each of four solver calls.')
if __name__=='__main__':
    observe()
