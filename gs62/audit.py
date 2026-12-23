"""Optional check by direct determinants and ranks using python-flint."""
from pathlib import Path
import json
from flint import fmpz_mat, nmod_mat

spec=json.loads(Path('inputs/witness833.json').read_text())
other=json.loads(Path("inputs/other832.json").read_text())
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

old=[[1]*396]+[[(1-a*b)//2 for a,b in zip(row,H[0])] for row in H[1:]]
old_det=abs(int(fmpz_mat(old).det()))
def make(spec):
    row,col=map(set,(spec['row_flips'],spec['column_flips']))
    U=[[v*(-1 if i in row else 1)*(-1 if j in col else 1)
        for j,v in enumerate(line)] for i,line in enumerate(H)]
    W=[[(1-a)//2 for a in line] for line in U]
    F=[]
    for x in W:
        a,b,c=(x[j] for j in indices)
        v=sorted((a,b,c))[1]
        F.append(x+[v,a+b-v,a+c-v,b+c-v])
    return U,W,F
def direct(top,ds,e):
    a,b,c=(ds[j] for j in indices)
    ns=ds+[a+b-ds[-1],a+c-ds[-1],b+c-ds[-1]]
    assert all(0<=x<16 for x in ns)
    M=top+[[int(bool(d&bit)) for d in ns] for bit in (1,2,4,8)]
    signed=int(fmpz_mat(M).det())
    rank=nmod_mat(M,3).rank()
    assert abs(signed)==3**e and rank==400-(e!=0)
    return (1 if signed>0 else -1, rank)

U,W,F=make(spec)
new_det=abs(int(fmpz_mat(W).det()))
old_sign=abs(int(fmpz_mat(H).det()))
assert old_sign==old_det<<395
ones=fmpz_mat([[1]]*396)
p=sum(fmpz_mat(U).solve(ones).entries())
assert 2*new_det==old_det*abs(1-p)
print('Orientation identity checked. Absolute determinant ratio truncated to six decimals',
      str(new_det//old_det)+'.'+str((new_det*10**6//old_det)%10**6).zfill(6))
assert 9543095*old_det<=new_det*10**6<9543096*old_det
k=[int(x) for x in Path('inputs/cofactors.txt').read_text().splitlines()]
assert abs(k[-1])==new_det
assert all(sum(row[j]*k[j] for j in range(397))==0 for row in F)
digits=[[int(x,16) for x in line] for line in Path('inputs/digits.txt').read_text().splitlines()]
for e in [832,833]:
    main=json.loads(Path(f'inputs/witness{e}.json').read_text())
    assert make(main)[2]==F
    digits.append(main['digits'])
for e in (0,1,100,512,831,832,833):
    print('Depth',e,'determinant sign and ternary rank',direct(F,digits[e],e))
assert len(other)==8
for s in other:
    direct(make(s)[2],s['digits'],832)
print('All eight earlier orientations at 832 passed the direct calculation.')
