"""Read field operation tables in arbitrary names, without using any field tables.
Only needs a coordinate plane with all its row and column levels present."""
from itertools import product
from pathlib import Path
import sys,json
from recover import candidates,info,ratios,transpose

def read(grid):
    R=[int(r[::-1],2) for r in grid]
    C=transpose(R,len(R))
    k,q=info(C)
    if k<3 or q<5:return None
    _,_,X,Y,S,_=next(candidates(R,C,k,q))
    labels=ratios(q,R,Y,S)
    triple=(0,1,2)
    p,d,r=(0,1),(0,2),(1,2)
    assert len(X[triple])==len(Y[triple])==(q-1)**2
    tab=[(labels[i][p],labels[i][d],labels[i][r]) for i in X[triple]]
    # Level 0 is chosen as the identity on the first two scales.
    # The printed names for the nonzero levels start at 1.
    c1,=[c for a,b,c in tab if a==b==0]
    second={b:a+1 for a,b,c in tab if c==c1}
    third={c:second[b] for a,b,c in tab if a==0}
    mul=[[0]*q for _ in range(q)]
    for a,b,c in tab:mul[a+1][third[c]]=second[b]
    assert all(set(row)==set(range(q)) for row in mul[1:])
    neg1=max(i for i in range(1,q) if mul[i][i]==1)
    pairs=[(p,{j:j+1 for j in range(q-1)}),(d,second),(r,third)]
    probes=[next(i for i in X[s] if table[labels[i][s]]==neg1) for s,table in pairs]
    y,=[j for j in Y[triple] if all(not (R[i]>>j&1) for i in probes)]
    step={}
    for i,s in enumerate(S):
        if 0 in s and set(s)<=set(triple) and not (R[i]>>y&1):
            a=labels[i][p]+1 if 1 in s else 0
            b=second[labels[i][d]] if 2 in s else 0
            step[a]=mul[neg1][b]
    assert len(step)==q
    K=range(q)
    add=[list(K)]
    for a in range(1,q):
        inv=mul[a].index(1)
        add.append([mul[a][step[mul[inv][b]]] for b in K])
    for a,b,c in product(K,repeat=3):
        assert add[a][b]==add[b][a] and mul[a][b]==mul[b][a]
        assert add[a][0]==mul[a][1]==a and 0 in add[a]
        assert mul[a][mul[b][c]]==mul[mul[a][b]][c]
        assert add[a][add[b][c]]==add[add[a][b]][c]
        assert mul[a][add[b][c]]==add[mul[a][b]][mul[a][c]]
    x=0
    for char in range(1,q+1):
        x=add[x][1]
        if x==0:break
    return dict(order=q,characteristic=char,add=add,multiply=mul)

if __name__=='__main__':
    for i,s in enumerate(Path(sys.argv[1]).read_text().splitlines(),1):
        obj=read(s.split())
        if obj:print(json.dumps(dict(grid=i,**obj),separators=(',',':')))
