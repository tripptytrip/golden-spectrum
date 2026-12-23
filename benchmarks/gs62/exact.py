"""Solve all 834 complete systems over the rationals and check in integers."""
import csv
from pathlib import Path
from hashlib import sha256
from flint import fmpz_mat as Z
from probe import matrix_rows, k, index, top

def check(out):
    f=Path(out)
    b=Z(400,1,[int(i==index) for i in range(400)])
    fixed=Z([[(row>>j)&1 for j in range(400)] for row in top])
    with f.open('w') as h:
        writer=csv.writer(h,lineterminator='\n')
        writer.writerow(['depth','max_abs_numerator','bad_binary64_range','numerators_sha256'])
        for e in range(834):
            low=matrix_rows(e)[396:]
            tail=Z([[(row>>j)&1 for j in range(400)] for row in low])
            A=Z(400,400,fixed.entries()+tail.entries()).transpose()
            x=A.solve(b)
            q=3**e
            nums=[t*q for t in x.entries()]
            assert all(t.denominator==1 for t in nums)
            n=[int(t) for t in nums]
            assert A*Z(400,1,n)==q*b
            assert n[396:]==[k[index]*w for w in (1,2,4,8)]
            assert x[396,0].denominator==q
            limit=((1<<53)-1)<<971
            digest=sha256(''.join(str(v)+'\n' for v in n).encode()).hexdigest()
            writer.writerow([e,max(map(abs,n)),int(max(map(abs,n))>limit*q),digest])
            if e%150==0:
                print('Solved and checked through',e,flush=True)
    print('All 834 complete rational solutions and 3,336 individual coordinates agree.')
if __name__=='__main__':
    check('exact.csv')
