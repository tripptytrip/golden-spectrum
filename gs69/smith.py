"""Separate arithmetic check from a zero-depth panel and four exact dual columns."""
from flint import fmpz_mat
from pathlib import Path
import json
from relations import extract, entries

src=json.loads(Path('inputs/anonymous.json').read_text())
out=json.loads(Path('data/decoded.json').read_text())
rels=extract(src['groups'],Path('data/candidates.txt').read_text(),401,False)
def dense(i):
    a=[0]*401
    for k,t in entries(rels[i]):a[k]=t
    return a
panels=src['panels']
fixed=set.intersection(*map(set,panels))
tails=[sorted(set(r)-fixed) for r in panels]
zero=[i for i,(e,_) in enumerate(out['results']) if not e]
assert zero==[693]
# The common 397 groups followed by the four baseline rows are an
# integer basis because their determinant is a unit over the integers.
T=fmpz_mat([dense(i) for i in sorted(fixed)+tails[693]])
t=T.det()
print('Baseline determinant',t)
assert abs(t)==1
E=fmpz_mat([[int(i==j+397) for j in range(4)] for i in range(401)])
columns=T.solve(E)
U=fmpz_mat([[int(columns[i,j]) for j in range(4)] for i in range(401)])
assert T*U==E
# In these coordinates the first 397 unit vectors are relations for
# every panel. Dropping them leaves the four private coordinates.
A=fmpz_mat([dense(i) for i in range(len(rels))])*U
x=list(map(int,out['values']))
assert len(x)==len(rels)
q=3**833
baseline=fmpz_mat([[x[i]] for i in tails[693]])
b=A*baseline
assert all(int(b[i,0])%q==v for i,v in enumerate(x))
print('Group values verified',len(x),flush=True)
depth={}
for ids,(e,_) in zip(tails,out['results'],strict=True):
    D=fmpz_mat([[A[i,j] for j in range(4)] for i in ids])
    assert abs(int(D.det()))==3**e
    S=D.snf()
    assert all(abs(int(S[i,i]))==1 for i in range(3))
    depth[e]=abs(int(S[3,3]))
assert sorted(depth)==list(range(834))
assert all(a==3**e for e,a in depth.items())
print('Verified 834 Smith forms. Every quotient cyclic, 0 through 833.',flush=True)
