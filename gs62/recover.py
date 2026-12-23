"""Finite decoder. Reads only a JSON array of answers and group lists.
No generator, prime values, group coordinates or target designs are used.
Integers store bit masks for the two nonzero entries of ternary vectors.
"""
from itertools import combinations,product
import json,sys
from math import gcd
from pathlib import Path

def add(x,y):
    a,b=x
    c,d=y
    return (a&~(c|d))|(c&~(a|b))|(b&d), (b&~(c|d))|(d&~(a|b))|(a&c)

def pm(z,k):
    return z if k==1 else z[::-1]

def val(z,i):
    return ((z[0]>>i)&1)-((z[1]>>i)&1)

def bits(row):
    a=b=0
    for i,x in enumerate(row):
        if x%3==1:a|=1<<i
        if x%3==2:b|=1<<i
    return a,b

def rank_rows(rows,allowed):
    """Return a systematic basis of the row space, pivoting on the given indices."""
    mask=sum(1<<i for i in allowed)
    piv={}
    for x in rows:
        for i,y in piv.items():
            k=val(x,i)
            if k:x=add(x,pm(y,-k))
        have=(x[0]|x[1])&mask
        if not have:
            if x!=(0,0):raise ValueError('reference fails to span a direction on the targets')
            continue
        i=(have&-have).bit_length()-1
        x=pm(x,val(x,i))
        for j,y in list(piv.items()):
            k=val(y,i)
            if k:piv[j]=add(y,pm(x,-k))
        piv[i]=x
    return piv

def circuits(cols):
    """Find four-column dependences with all coefficients nonzero."""
    seen={}
    found={}
    for i,j in combinations(cols,2):
        for s in (1,-1):
            x=add(cols[i],pm(cols[j],s))
            if x==(0,0):raise ValueError('proportional columns')
            flip=1 if x[0]>x[1] else -1
            key=pm(x,flip)
            if key in seen:
                u,v,g,h=seen[key]
                if len({i,j,u,v})!=4:raise ValueError('short dependence')
                supp=frozenset((i,j,u,v))
                found[supp]={i:flip,j:flip*s,u:-g,v:-h}
            else:seen[key]=i,j,flip,flip*s
    return found

def path_forms(cols,d):
    """Use a path of four-term relations to enumerate all nowhere-zero forms.
    Each partial assignment is a bitmask of minus signs. One sign is fixed.
    """
    rel=circuits(cols)
    if len(rel)!=d-2:raise ValueError('reference failed the circuit count')
    a,=set.intersection(*(set(q) for q in rel))
    degree={i:0 for i in cols}
    for q in rel:
        for i in q:degree[i]+=1
    start=next(q for q in rel if sum(degree[t]==1 for t in q)==2)
    assigned={a}
    forms=[0]
    lengths=[]
    while rel:
        supp=start if len(assigned)==1 else next(q for q in rel if len(q&assigned)==2)
        terms=rel.pop(supp)
        new=supp-assigned
        assert len(new)==(3 if len(assigned)==1 else 2)
        old=supp&assigned
        options=[(sum(terms[i]*k for i,k in zip(new,signs)),
                  sum(1<<i for i,k in zip(new,signs) if k==-1))
                 for signs in product((1,-1),repeat=len(new))]
        out=[]
        for z in forms:
            c=sum(terms[i]*(1-2*((z>>i)&1)) for i in old)
            for t,mask in options:
                if (t+c)%3==0:out.append(z|mask)
        forms=out
        assigned.update(new)
        lengths.append(len(forms))
    assert set(cols)==assigned and lengths==list(range(3,d+1))
    return forms,a

def axes(table):
    rows=table['answers']
    ref=table['reference']
    d=1+len(ref)//2
    n=len(rows[0])
    assert d>=5 and len(set(ref))==len(ref)==2*d-2
    assert all(len(y)==n and set(y)<=set('012') for y in rows)
    if len(rows)<d+1:raise ValueError('too few observations')
    mat=[bits(ord(c)-ord(b) for c,b in zip(row,rows[0])) for row in rows[1:]]
    piv=rank_rows(mat,ref)
    if len(piv)!=d:raise ValueError('rank shortfall')
    cols={i:bits(val(y,i) for y in piv.values()) for i in ref}
    forms,centre=path_forms(cols,d)
    # Extend each form through the simultaneous observations on the targets.
    basis=[]
    for z in forms:
        x=(0,0)
        for i,y in piv.items():x=add(x,pm(y,1-2*((z>>i)&1)))
        assert (x[0]|x[1])==(1<<n)-1 and (x[0]&x[1])==0
        assert all(val(x,i)==1-2*((z>>i)&1) for i in ref)
        basis.append(x)
    assert len(rank_rows(basis,ref))==d
    return [sum(1<<j for j,x in enumerate(basis) if val(x,i)==-1) for i in range(n)],d,centre

def valuations(masks,d):
    """Smith exponents at three. Integer elimination uses only 3-adic units.
    Orient rows toward a central row to reduce fill in the sparse matrix.
    """
    allbits=(1<<d)-1
    def orient(x):
        return x if 2*x.bit_count()<=d else x^allbits
    def score(v):
        return sum(orient(x^v).bit_count() for x in masks)
    centre=min(masks,key=score)
    rows=[orient(x^centre) for x in masks if x!=centre]
    assert len(rows)+1==len(masks) and 0 not in rows
    # Normalize the first row to +1, clear a column, remove the unit -2.
    common=0
    for row in rows:common|=row
    avail=allbits^common
    pivot=(avail&-avail) if avail else 1
    small=[]
    for x in rows:
        if x&pivot:x^=allbits
        row={}
        while x:
            j=x&-x
            row[j]=1
            x-=j
        small.append(row)
    small.sort(key=len,reverse=True)
    exponent=0
    result=[0]
    while small:
        piv={}
        rest=[]
        def clear(r):
            # A pivot row has zeroes in all earlier pivot columns.
            if not any(c in piv for c in r):return
            for j,t in piv.items():
                if j not in r:continue
                a=r.pop(j)
                b=t[j]
                if b!=1:
                    for i in r:r[i]*=b
                for i,c in t.items():
                    if i==j:continue
                    v=r.get(i,0)-a*c
                    if v:r[i]=v
                    else:r.pop(i,None)
                # Strip common unit factors only, to control integer swell.
                if b not in (1,-1) and r:
                    g=gcd(*r.values())
                    while g and g%3==0:g//=3
                    if g>1:
                        for i in r:r[i]//=g
        for r in reversed(small):
            clear(r)
            j=next((c for c,k in r.items() if k%3),None)
            if j is not None:
                piv[j]=r
                result.append(exponent)
            elif r:rest.append(r)
        small=[]
        for r in rest:
            clear(r)  # also remove the pivots found after this row
            if r:
                assert all(a%3==0 for a in r.values())
                small.append({i:a//3 for i,a in r.items()})
        exponent+=1
    return result

def decode(table):
    masks,d,centre=axes(table)
    spectra=[valuations([masks[i] for i in panel],d) for panel in table['panels']]
    return dict(d=d,anchor=centre,masks=[hex(x) for x in masks],spectra=spectra)

if __name__=='__main__':
    table=json.loads(Path(sys.argv[1]).read_text())
    result=decode(table)
    Path(sys.argv[2]).write_text(json.dumps(result,separators=(',',':'))+'\n')
