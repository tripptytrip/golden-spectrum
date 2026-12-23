"""Optional LP64 LAPACK test on the targets and paired controls. Needs system liblapack.so.3."""
import ctypes as ct
import csv
from fractions import Fraction
import random
from sweep import binary
import numpy as np
from probe import matrix_rows,k,index

# Standard LAPACK Fortran interface. The system library uses 32-bit integers.
fn=ct.CDLL('liblapack.so.3').dsgesv_
pi=ct.POINTER(ct.c_int32)
pd=ct.POINTER(ct.c_double)
ps=ct.POINTER(ct.c_float)
fn.argtypes=[pi,pi,pd,pi,pi,pd,pi,pd,pi,pd,ps,pi,pi]
fn.restype=None

def solve(A,b):
    A=np.array(A,dtype=np.float64,order='F',copy=True)
    bb=np.array(b,dtype=np.float64,copy=True)
    n=ct.c_int32(len(A))
    assert A.shape==(n.value,n.value) and bb.shape==(n.value,)
    nrhs=ct.c_int32(1)
    it,info=ct.c_int32(),ct.c_int32()
    p=np.zeros(n.value,dtype=np.int32)
    x=np.zeros_like(bb)
    w=np.zeros_like(bb)
    sw=np.zeros(n.value*(n.value+1),dtype=np.float32)
    fn(n,nrhs,A.ctypes.data_as(pd),n,p.ctypes.data_as(pi),bb.ctypes.data_as(pd),n,
       x.ctypes.data_as(pd),n,w.ctypes.data_as(pd),sw.ctypes.data_as(ps),it,info)
    return x,it.value,info.value

def run():
    b=np.zeros(400)
    b[index]=1
    assert np.array_equal(solve(np.eye(400),b)[0],b)
    pos=[i for i in range(400) if i not in (104,377,305,396,397,398,399,index)]
    with open('mixed.csv','w') as h:
        w=csv.writer(h,lineterminator='\n')
        w.writerow(['e','design','iterations','info','x397','relative','scaled_residual'])
        for e in range(780,834):
            F=binary(matrix_rows(e)).astype(float)
            for which in ['GS62','control']:
                if which=='control':
                    order=pos[:]
                    random.Random(620000+e).shuffle(order)
                    F[396:,pos]=F[396:,order]
                digits=np.array([1,2,4,8])@F[396:]
                denominator=sum(int(d)*c for d,c in zip(digits,k))
                if which=='GS62':
                    assert denominator==3**e
                ref=Fraction(k[index],denominator)
                A=F.T
                x,it,info=solve(A,b)
                assert info>=0
                if info or not np.isfinite(x).all():
                    w.writerow([e,which,it,info,'','',''])
                    continue
                err=float(abs(Fraction(float(x[396]))/ref-1))
                r=np.linalg.norm(A@x-b,np.inf)/(np.linalg.norm(A,np.inf)*np.linalg.norm(x,np.inf)+1)
                w.writerow([e,which,it,info,x[396],err,r])
    print('Checked mixed precision on 54 pairs.')
if __name__=='__main__':
    run()
