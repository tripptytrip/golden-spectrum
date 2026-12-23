"""Sensitivity check fixed in plan.md after the primary comparison."""
import random
import csv
from fractions import Fraction
from mixed import solve,binary,np
from probe import matrix_rows,k
from flint import fmpz_mat as Z

def run():
    options=[j for j in range(396) if j not in (7,104,377,305) and k[j]]
    with open('variants.csv','w') as h:
        w=csv.writer(h,lineterminator='\n')
        w.writerow(['depth','trial','seed','rhs_index','info','iterations','relative','exact_retry','direct_miss','policy_miss'])
        for e in range(780,834):
            A=binary(matrix_rows(e)).astype(float).T
            for trial in range(4):
                seed=6200000+4*e+trial
                rng=random.Random(seed)
                j=rng.choice(options)
                p=list(range(400))
                q=p.copy()
                rng.shuffle(p)
                rng.shuffle(q)
                target=q.index(396)
                M=A[np.ix_(p,q)]
                b=np.zeros(400)
                b[p.index(j)]=1
                x,it,info=solve(M,b)
                retry=(info!=0 or it<0 or not np.isfinite(x).all())
                mat=Z(M.astype(int).tolist())
                rhs=Z(400,1,b.astype(int).tolist())
                truth=mat.solve(rhs)
                assert mat*truth==rhs
                y=truth[target,0]
                ref=Fraction(int(y.numerator),int(y.denominator))
                assert ref==Fraction(k[j],3**e)
                err=None if info or not np.isfinite(x).all() else abs(Fraction(float(x[target]))/ref-1)
                miss=(err is None or err>Fraction(1,10**6))
                w.writerow([e,trial,seed,j,info,it,'' if err is None else float(err),int(retry),int(miss),int(miss and not retry)])
    print('216 variants checked against full rational solutions.')
if __name__=='__main__':
    run()
