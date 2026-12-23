"""Blind decoder for panels sharing all but four rows.
Reads the anonymous table only. No witness, known order or list of depths.
"""
from pathlib import Path
import json
import sys
from recover import axes

def project(masks, common, d):
    """Clear one anchor, then use 3-unit pivots in a fraction-free elimination."""
    anchor = masks[common[0]]
    low = (1 << (d-1))-1
    def norm(x):
        t = x ^ anchor
        return (t ^ (low if t>>(d-1) else 0)) & low
    n = d-5
    assert len(common) == n+1
    order = list(range(d-1))
    rows = [[(norm(masks[i]) >> j)&1 for j in order] for i in common[1:]]
    prev = 1
    for i,row in enumerate(rows):
        h = next(j for j in range(i,d-1) if row[j]%3)
        if h != i:
            order[i],order[h] = order[h],order[i]
            for t in rows:
                t[i],t[h] = t[h],t[i]
        p = row[i]
        suffix = row[i+1:]
        for r in rows[i+1:]:
            u = r[i]
            r[i] = 0
            r[i+1:] = [(p*a-u*b)//prev for a,b in zip(r[i+1:],suffix)]
        prev = p
    # In the new order the common rows are [P | Q]. delta is det P.
    # The last four rows of each panel are [Y | Z].
    delta = prev
    assert delta%3
    columns = []
    for b in range(4):
        v = [0]*(d-1)
        v[n+b] = delta
        for i in reversed(range(n)):
            q = -sum(x*y for x,y in zip(rows[i][i+1:],v[i+1:]))
            v[i],r = divmod(q,rows[i][i])
            assert r == 0
        out = [0]*(d-1)
        for i,j in enumerate(order):
            out[j] = v[i]
        columns.append(out)
    def residual(i):
        x = norm(masks[i])
        on = [j for j in range(d-1) if (x>>j)&1]
        return [sum(col[j] for j in on) for col in columns]
    assert all(residual(i)==[0]*4 for i in common)
    return residual,abs(delta)**3

def det3(a,b,c):
    return (a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])
            +a[2]*(b[0]*c[1]-b[1]*c[0]))

def summary(rows,scale):
    if len(rows)!=4:
        raise ValueError('Expected four additional rows')
    def minor(i,j):
        return det3(*(r[:j]+r[j+1:] for r in rows[:i]+rows[i+1:]))
    val = abs(sum((-1)**j*x*minor(0,j) for j,x in enumerate(rows[0])))
    determinant,remainder = divmod(val,scale)
    if remainder or not determinant:
        raise ValueError('Nonintegral or singular determinant')
    if not any(minor(i,j)%3 for i in range(4) for j in range(4)):
        raise ValueError('More than one nonunit. This shortcut requires rank at least three.')
    e = 0
    while determinant%3==0:
        e += 1
        determinant //= 3
    return e,determinant

def decode(table):
    panels=table['panels']
    masks,d,centre=axes(table)
    common=sorted(set.intersection(*map(set,panels)))
    fixed=set(common)
    residual,scale=project(masks,common,d)
    data=[summary([residual(i) for i in panel if i not in fixed],scale) for panel in panels]
    return dict(d=d,anchor=centre,masks=list(map(hex,masks)),common=common,results=data)

if __name__=='__main__':
    table=json.loads(Path(sys.argv[1]).read_text())
    answer=decode(table)
    Path(sys.argv[2]).write_text(json.dumps(answer,separators=(',',':'))+'\n')
    pairs=answer['results']
    print('Panels',len(pairs),'different depths',len(set(e for e,q in pairs)),
          'minimum',min(e for e,q in pairs),'maximum',max(e for e,q in pairs),
          'largest residual factor',max(q for e,q in pairs))
