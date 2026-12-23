"""Exploratory paired control for the numerical experiment."""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
import csv
import random
from fractions import Fraction
from flint import fmpz_mat as Z
import numpy as np
from probe import index,k,matrix_rows
from sweep import binary

def run():
    frozen={104,377,305,396,397,398,399,index}
    positions=[j for j in range(400) if j not in frozen]
    assert len(positions)==392
    b=np.zeros(400)
    b[index]=1
    rhs=Z(400,1,b.astype(int).tolist())
    with open('paired.csv','w') as h:
        w=csv.writer(h,lineterminator='\n')
        w.writerow(['e','seed','reference','x397','relative','wrong_sign','scaled_residual','denominator_digits'])
        for e in range(780,834):
            seed=620000+e
            order=positions[:]
            random.Random(seed).shuffle(order)
            F=binary(matrix_rows(e)).astype(float)
            tail=F[396:].copy()
            F[396:,positions]=tail[:,order]
            assert np.array_equal(F[396:]@F[396:].T,tail@tail.T)
            assert np.array_equal(F[396:,list(frozen)],tail[:,list(frozen)])
            A=F.T
            digits=np.array([1,2,4,8])@F[396:]
            target=sum(int(d)*c for d,c in zip(digits,k))
            assert target!=0
            ref=Fraction(k[index],target)
            mat=Z(A.astype(int).tolist())
            y=mat.solve(rhs)
            assert mat*y==rhs
            assert ref==Fraction(int(y[396,0].numerator),int(y[396,0].denominator))
            x=np.linalg.solve(A,b)
            err=float(abs(Fraction(float(x[396]))/ref-1))
            r=np.linalg.norm(A@x-b,np.inf)/(np.linalg.norm(A,np.inf)*np.linalg.norm(x,np.inf)+1)
            w.writerow([e,seed,float(ref),x[396],err,int((ref>0)!=(x[396]>0)),r,len(str(ref.denominator))])
    print('Checked 54 paired controls against rational solutions.')
if __name__=='__main__':
    run()
