"""Construction and external scoring for the 401-switch comparison."""
from pathlib import Path
import sys
from panels import panels, frame
from observe import hidden, verify, order
from blind import encode, inspect, lift, sheets

ALL=(1<<401)-1
def norm(x):
    return min(x,x^ALL)


def design():
    chosen=[(e,r) for g,b,e,r in panels() if g==3 and b in (1,3)]
    assert [e for e,_ in chosen]==list(range(11))
    masks=[[norm(x) for x in r] for e,r in chosen]
    anchor=masks[0][6]
    _,k,ctrl=frame()
    active=set(range(16))|set(range(56,106))
    assert all(j+15 in active for j in ctrl[3])
    union=set().union(*masks)
    assert len(union)==411
    compact={x^anchor for x in union if all(i in active for i in indices(x^anchor))}
    # Measure neighbouring groups and successive partial flips on the active positions.
    totals={0}|{1<<i for i in active}
    for v in sorted(compact):
        z=0
        for i in indices(v):
            z|=1<<i
            totals.add(z)
    first=union|{x^anchor for x in totals}
    # Disjoint supports C_i and P_(i+1) cover every inactive block.
    # Their union, followed by the active singletons, reverses all signs.
    pieces=[]
    for c in sorted(j for b,path in ctrl.items() if b!=3 for j in path):
        pieces.extend([masks[0][15+c]^anchor,masks[0][15+c+2]^anchor])
    pieces += [1<<i for i in range(396,401)] + [1<<i for i in sorted(active)]
    z=0
    for t in pieces:
        assert z&t==0
        z |= t
        totals.add(norm(z))
    assert z==ALL
    groups=sorted(union|{x^anchor for x in totals})
    return masks,groups,chosen,first


def indices(x):
    while x:
        yield (x&-x).bit_length()-1
        x&=x-1


def solve(A,b,q):
    table=[[x%q for x in r]+[v%q] for r,v in zip(A,b,strict=True)]
    for i in range(len(A)):
        j=next(j for j in range(i,len(A)) if table[j][i]%3)
        table[i],table[j]=table[j],table[i]
        z=pow(table[i][i],-1,q)
        table[i]=[(s*z)%q for s in table[i]]
        for j,r in enumerate(table):
            if i!=j:
                table[j]=[(x-r[i]*y)%q for x,y in zip(r,table[i])]
    return [r[-1] for r in table]


def truth(rows,q):
    # Independently compute the primitive coordinate on the actual design.
    _,k,_=frame()
    A=[[1-2*(r>>i&1) for i in range(15)] for r in rows[1:16]]
    rhs=[-sum(v*(1-2*(r>>(i+15)&1)) for i,v in enumerate(k)) for r in rows[1:16]]
    z=solve(A,rhs,q)+k
    total=sum(z)
    def dot(r):return (total-2*sum(z[i] for i in indices(r)))%q
    assert all(dot(r)==0 for r in rows)
    return dot


def trial(full=False):
    masks,groups,chosen,first=design()
    root=Path('inputs')
    tab,_,original,perms,qs=hidden(root,401,[groups])
    wanted=set(tab['panels'][0])
    move=sum(1<<j for j in range(1,400,2))
    picked=sorted(wanted)
    idx={original[i]^move:j for j,i in enumerate(picked)}
    assert set(idx)==set(groups)
    if full:
        short=dict(answers=[''.join(w[i] for i in picked) for w in tab['answers']])
        verify(root,401,short,[original[i] for i in picked],[perms[i] for i in picked],qs)
    cols=encode(tab['answers'])
    parts=[cols[i] for i in picked]
    order_panels=order(68,'eleven',range(11))
    lists=[sorted(idx[r] for r in masks[t]) for t in order_panels]
    assert len(first)==552
    try:
        inspect([parts[idx[i]] for i in sorted(first)],401)
    except ValueError as failure:
        assert 'Only 150 independent four-term rows, need 151' in str(failure)
        print("First 552 groups.",failure)
    else:
        raise AssertionError("Unexpected complete certificate")
    rel=inspect(parts,401)
    print("Groups",len(parts),"including 411 across panels. Independent short equations",len(rel))
    results=[lift(len(parts),rel,panel) for panel in lists]
    checks=0
    for t,(depth,y) in sorted(zip(order_panels,results)):
        assert depth==t+1
        q=3**depth
        dot=truth(chosen[t][1],q)
        expected=[]
        for i in picked:
            # Class 1 in the canonical partition fixes the sign of each colour.
            name=next(int(w[i]) for w in tab['answers'] if w[i]!=tab['answers'][0][i])
            slope=perms[i].index(name)-perms[i].index(int(tab['answers'][0][i]))
            expected.append(dot(original[i]^move)*(1 if slope%3==1 else -1)%q)
        j=next(i for i,x in enumerate(expected) if x%3)
        u=pow(expected[j],-1,q)*y[j]%q
        assert u%3 and all((a*u-b)%q==0 for a,b in zip(expected,y,strict=True))
        levels=sheets(y,depth)
        assert all(any(c in '12' for c in row) for row in levels)
        checks+=len(y)*depth
        print('Depth',depth,'level sizes',*[row.count('0') for row in levels])
    print("All lifts agree up to one unit per panel.",checks,"group-level checks.")


if __name__=='__main__':
    trial('--full' in sys.argv)
