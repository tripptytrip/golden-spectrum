"""Tests using only the anonymous table and the saved answer."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from hashlib import sha256
from relations import extract,entries,certified
from decode import decode,dot


def quick(doc,out):
    n=len(doc['panels'][0])
    rel=extract(doc['groups'],Path('data/candidates.txt').read_text(),n,False)
    links=[dict(entries(r)) for r in rel if (r[0]|r[1]).bit_count()==3]
    assert len(links)==399 and certified(links,n)
    # Removing any check or reversing just one repeated incidence breaks the certificate.
    for j in range(len(links)):
        assert not certified(links[:j]+links[j+1:],n)
    count=[sum(i in r for r in links) for i in range(n)]
    for r in links:
        i=next(i for i in r if count[i]==2)
        r[i]*=-1
        assert not certified(links,n)
        r[i]*=-1
    q=3**833
    x=list(map(int,out['values']))
    assert len(x)==len(rel) and all(0<=t<q for t in x) and any(t%3 for t in x)
    piv={a.bit_length()-1:x[i] for i,(a,b) in enumerate(rel) if not b and a.bit_count()==1}
    assert len(piv)==n
    assert all((sum(piv[i]*t for i,t in entries(r))-v)%q==0 for r,v in zip(rel,x,strict=True))
    fixed=set.intersection(*map(set,doc['panels']))
    assert len(fixed)==397 and all(not x[i] for i in fixed)
    assert sorted(e for e,w in out['results'])==list(range(834))
    for panel,(e,w) in zip(doc['panels'],out['results'],strict=True):
        ids=sorted(set(panel)-fixed)
        assert len(ids)==4
        if e==833:
            assert not w and all(not x[i] for i in ids)
        else:
            assert sorted(map(abs,w))==[1,2,4,8]
            assert dot(w,[x[i] for i in ids])%q==3**e
    print('399 deletions and 399 incidence errors rejected. All 4533 relations and 833 sums agree.')


def shuffled(doc,out,binary):
    def shuffle(n,tag):
        return sorted(range(n),key=lambda j:sha256(f'gs69-{tag}-{j}'.encode()).digest())
    indices=shuffle(len(doc['groups']),'groups')
    inverse={g:i for i,g in enumerate(indices)}
    primes=shuffle(len(doc['groups'][0]),'tests')
    labels=shuffle(len(doc['panels']),'panels')
    # Reorder the tests, then take fresh names in order of first occurrence.
    parts=[]
    sign=[]
    for g in indices:
        col=[doc['groups'][g][i] for i in primes]
        names=list(dict.fromkeys(col))
        sign.append(1 if (int(names[1])-int(names[0]))%3==1 else -1)
        parts.append(''.join(str(names.index(s)) for s in col))
    panels=[sorted([inverse[j] for j in doc['panels'][k]]) for k in labels]
    with redirect_stdout(StringIO()):
        new=decode(dict(groups=parts,panels=panels),binary)
    q=3**833
    x=list(map(int,out['values']))
    y=list(map(int,new['values']))
    i=next(i for i,j in enumerate(indices) if x[j]%3)
    s=y[i]*pow(sign[i]*x[indices[i]],-1,q)%q
    assert s in (1,q-1)
    assert all((s*t*x[j]-v)%q==0 for t,j,v in zip(sign,indices,y,strict=True))
    fixed=set.intersection(*map(set,panels))
    for k,(e,w),p in zip(labels,new['results'],panels,strict=True):
        f,old=out['results'][k]
        assert e==f
        if not old:
            assert not w and e==833
            continue
        terms=sorted(set(p)-fixed)
        corr={indices[i]:(s*sign[i]*a)%q for i,a in zip(terms,w,strict=True)}
        assert [corr[i] for i in sorted(corr)]==[a%q for a in old]
    print('Fresh permutations of tests, groups and panels reproduce all depths, values and signed weights.')


if __name__=='__main__':
    doc=json.loads(Path('inputs/anonymous.json').read_text())
    out=json.loads(Path('data/decoded.json').read_text())
    quick(doc,out)
    if len(sys.argv)>1:shuffled(doc,out,sys.argv[1])
