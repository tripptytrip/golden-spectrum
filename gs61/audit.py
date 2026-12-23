"""Optional second calculation with python-flint. Reads only the witness and cofactor files.
Rebuild the Paley array. Enumerate opposite pairs of residual triples.
Use a direct rational solve in place of the four refinement steps.
"""
from pathlib import Path
from itertools import combinations,product
from collections import defaultdict
from math import gcd,comb
import json
from flint import fmpz_mat, nmod_mat

spec=json.loads(Path('inputs/witness.json').read_text())
digits=spec['digits']
indices=[104,377,305]
q=197
G=fmpz_mat(198,198)
for i in range(198):
    for j in range(198):
        if i==j: continue
        G[i,j]=1 if q in (i,j) or pow((i-j)%q,98,q)==1 else -1
H=[[0]*396 for _ in range(396)]
for i in range(198):
    for j in range(198):
        t=int(G[i,j])
        H[i][j]=t+int(i==j)
        H[i][j+198]=H[i+198][j]=t-int(i==j)
        H[i+198][j+198]=-H[i][j]
T=fmpz_mat(H)
assert T*T.transpose()==396*fmpz_mat([[int(i==j) for j in range(396)] for i in range(396)])
for i,j in enumerate(spec['permutation']):
    H[i][j]*=-1
U=[[a*b for a,b in zip(row,H[0])] for row in H]
W=[[1]*396]+[[(1-a)//2 for a in row] for row in U[1:]]
F=[]
for row in W:
    a,b,c=(row[j] for j in indices)
    v=sorted((a,b,c))[1]
    F.append(row+[v,a+b-v,a+c-v,b+c-v])
for bit in (1,2,4,8):
    F.append([int(bool(d&bit)) for d in digits+[15,12,13]])
M=fmpz_mat(F)
assert abs(M.det())==3**831 and nmod_mat(F,3).rank()==399
print('Direct determinant and rank confirmed at 831.')
detW=int(fmpz_mat(W).det())
sol=fmpz_mat(W).solve(fmpz_mat([[r[396]] for r in F[:396]]))
k=[int((-detW*r).numerator) for r in sol.entries()]+[detW]
assert k==list(map(int,Path('inputs/cofactors.txt').read_text().split()))
assert gcd(*k)==1 and sum(x*y for x,y in zip(k,digits))==3**831
print('Reference vector from a rational solve agrees in all 397 positions.')

# Work up to reversal of nonzero residuals, retaining all compatible bits.
N=3**832
S=sum(max(x,0) for x in k)
assert 32*S<2*N and 18*S<N
special=indices+[396]
ordinary=[j for j in range(396) if j not in indices]
free=sum(max(k[j],0) for j in ordinary)
byrow=defaultdict(list)
for r in product(range(2),repeat=7):
    a,b,c,v,e,f,g=r
    z=(e+v-(a+b),f+v-(a+c),g+v-(b+c))
    if z>(0,0,0):
        scores={eps:free+sum(k[j]*(x if eps==1 else 1-x) for j,x in zip(special,r)) for eps in (1,-1)}
        byrow[z].append((scores,r))
assert len(byrow)==29
triples={t:int(fmpz_mat([list(r) for r in t]).det()) for t in combinations(sorted(byrow),3)}
assert max(map(abs,triples.values()))==9
best=defaultdict(int)
survivors=set()
largest=0
for rows in combinations(sorted(byrow),4):
    w=[(-1)**i*triples[rows[:i]+rows[i+1:]] for i in range(4)]
    largest=max(largest,sum(map(abs,w)))
    if gcd(*w)==0 or N%gcd(*w): continue
    key=tuple(sorted(map(abs,w)))
    for sign in (1,-1):
        options=[max(((abs(x)*score[1 if sign*x>=0 else -1],r) for score,r in byrow[z]))
                 for x,z in zip(w,rows)]
        bound=sum(t for t,r in options)
        best[key]=max(best[key],bound)
        if bound>=N:
            assert key==(6,6,6,9)
            assert all(len(byrow[z])==1 for z in rows)
            ds=[sum(abs(x)//3*(t if sign*x>=0 else 1-t) for x,t in zip(w,col))
                for col in zip(*(r for _,r in options))]
            survivors.add(tuple(ds))
assert largest==32
assert sum(sum(key)*S>=N for key in best)==18
assert len(survivors)==4
print('Residual rows up to sign',len(byrow),'sets of four',comb(29,4))
print('Surviving digits',sorted(survivors))

# Solve U^T x = 2 (centre - old digits) directly over the rationals.
margin=9*free+max(sum(x*k[j] for x,j in zip(ds,special)) for ds in survivors)-N//3
rhs=[]
cap=3*S*S+22000*S*margin
for j,x in enumerate(digits[:396]):
    if j in indices:
        assert all(ds[indices.index(j)] in (4,5) for ds in survivors)
        mid=9*S
    else:
        mid=min(18*S,max(0,9*S+5500*k[j]))
        cap+=min(mid,18*S-mid)**2
    rhs.append([mid-2*S*x])
assert cap<2575*4*S*S
Y=fmpz_mat(U).transpose().solve(fmpz_mat(rhs))
lb=0
for i,y in enumerate(Y.entries()):
    f=y/S
    a,b=int(f.numerator),int(f.denominator)
    delta=min(a%b,(-a)%b)
    lb+=(78 if i<197 else 91)*delta**2*10**9//(b*b)
assert lb>2670*10**9
print('Squared upper below 2575. Exact solution gives squared lower above 2670.')
print('Optional second calculation passed.')
