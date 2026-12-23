"""Compare outputs against concealed rows and exact equations. No pip dependencies."""
from collections import defaultdict
from itertools import permutations,combinations
from pathlib import Path
from math import prod,comb
import json,sys
from model import *
from views import raw,mask_order
from infer import read,points
from frame import frame,sub
from counter import projective,trace,zeros

def exact(pts):
    seen=defaultdict(list)
    out=set()
    for c,d in combinations(range(len(pts)),2):
        key=tuple(x+y for x,y in zip(pts[c],pts[d]))
        for a,b in seen[key]:
            assert len({a,b,c,d})==4
            out.add((a,b,c,d))
        seen[key].append((c,d))
    return out

def determinant(rows):
    return sum((-1)**sum(u>v for j,v in enumerate(p) for u in p[:j])*
               prod(rows[i][k] for i,k in enumerate(p)) for p in permutations(range(len(rows))))

def check_frame(f):
    A=f['anchors']
    assert f['index']==MOVED and len(A)==5 and len(f['steps'])==58
    det=determinant([[1]+[(u-1)//2 for u in CLOUD[h][:4]] for h in A])
    assert abs(det)==1
    def lift(v):
        assert sum(v)==1
        return tuple(sum(w*CLOUD[i][k] for w,i in zip(v,A,strict=True)) for k in range(9))
    assert list(map(lift,f['points']))==CLOUD
    assert lift(f['old'])==CLOUD[MOVED] and lift(f['new'])==EXTRA
    actual=sub(EXTRA,CLOUD[MOVED])
    assert f['same']==[(h,k) for h in range(64) for k in range(64)
                       if MOVED not in (h,k) and sub(CLOUD[h],CLOUD[k])==actual]
    print('Independent anchor determinant',det,'in scaled coordinates. All 65 points agree.')
    print('IDs',A,'old',f['old'],'new',f['new'],'step',f['shift'],'equivalent pairs',len(f['same']))

def distance(x,y):
    d=(x^y).bit_count()
    return min(d,9-d)

def compare(r,a,b):
    assert set(map(tuple,r['orig']['relations']))==a
    assert set(map(tuple,r['new']['relations']))==b
    assert r['changed']==[MOVED]

def controls():
    f=FAMILIES[3]
    x=f.start(GRID[0])
    p=197
    assert prime(p) and sum(f.norm(t)%p==0 for t in range(p))==1
    assert all(f.norm(t)%p for t in f.factors) and f.disc%p
    T=next(i for i in range(1,p+2) if f.read(f.power(f.beta,6*i))%p==0)
    L=projective(f,p)
    assert T==11 and L==539
    assert zeros(f,p,x,T,Family.read)==[16] and zeros(f,p,x,L,trace)==[555,1094]
    print('Tribonacci 197 mask 0. Index form hits [16] over 33. Trace hits [555, 1094] over 1617.')
    f=FAMILIES[2]
    p=223
    assert prime(p) and sum(f.norm(t)%p==0 for t in range(p))==3
    assert all(f.norm(t)%p for t in f.factors) and f.disc%p
    L=projective(f,p)
    masks=[131,135,195,199]
    a,b,c,d=[GRID[i] for i in masks]
    assert sub(a,b)==sub(c,d)
    hits=[zeros(f,p,f.start(GRID[i]),L,trace) for i in masks]
    assert L==37 and hits==[[22],[40],[17],[52]]
    w,x,y,z=[h[0]//3 for h in hits]
    assert (w-x-y+z)%L==6
    print('Plastic 223 masks',masks,'trace positions',[w,x,y,z],'error 6 modulo 37.')
    assert ROOT2.power(ROOT2.beta,2)==(2,0)
    print('Square root of two. Each member step multiplies by two, each j step by eight.')

def score(src,tmp):
    a,b=exact(CLOUD),exact(ALTERED)
    print(3*comb(64,4),'partitions.',len(a),'before,',len(b),'after,',len(a-b),'lost,',len(b-a),'gained.')
    predictions=json.loads((src/'reads.json').read_text())
    records=raw(src)
    assert list(predictions)==list(records)
    print('42 observations at',len({p for batch in records.values() for p,T,k in batch}),'distinct primes.')
    print('System / single wins / first two edges / all six edges / first exact pair-count graph and signed set / cloud at one')
    verified=0
    pred=[]
    repeating=src.name=='repeat'
    if repeating:
        first={p for batch in raw(src.parent).values() for p,T,k in batch}
        assert first.isdisjoint(p for batch in records.values() for p,T,k in batch)
    for f in FAMILIES:
        name=f.name
        assert len({f.norm(t) for t in f.factors})==9
        assert all(f.mul(f.factor(t,True),f.factor(t,False))==tuple(f.norm(t)*v for v in f.one)
                   for t in f.factors)
        for p,T,k in records[name]:
            assert prime(p) and 60000<p<=250000 and T>=8000
            assert f.disc%p and all(f.norm(t)%p for t in f.factors)
            if f.kind>1:assert sum(f.norm(x)%p==0 for x in range(p))==4-f.kind
            used={h%3 for h in k[:256]}
            size=p+(1 if f.kind==3 else -1)
            if repeating:
                assert p>150000 and used=={0,1,2}
            if name=='tribonacci' or used!={0}:assert size%(18*T)==0
            else:assert all(h%3==0 for h in k)
            j=[x//3 for x in k[256:320]]
            estimate=(j[3]+j[32]-j[50])%T
            actual=k[-1]//3
            err=(actual-estimate+T//2)%T-T//2
            pred.append((name,p,T,j[3],j[32],j[50],estimate,actual,err))
            assert abs(err)<=1
            assert (k[259]+k[288]-k[306]-k[-1])%(3*T)==0
        result=predictions[name]
        view=read(tmp/(name+'.txt'))
        assert all(result[k]==v for k,v in json.loads(json.dumps(points(view))).items())
        compare(result,a,b)
        masks=mask_order(name)
        for item in result['single']+result['joins']:
            assert bool(item['masks'])==(item['seq'][-1]==1152)
        inferred=[s['masks'] for s in result['single']+result['joins'] if s['masks']]
        for k,count,edges in result['hist']:
            assert count>=193600 and edges>=1152
            assert (str(k) in result['graphs'])==(edges==1152)
        for v in inferred+list(result['graphs'].values()):
            assert all(distance(v[i],v[h])==distance(masks[i],masks[h])
                       for i,h in combinations(range(256),2))
            verified+=1
        ge=next(n for n,r,e in result['hist'] if e==1152)
        eq=next(n for n,r,e in result['hist'] if r==193600)
        assert result['hist'][-1]==[6,193600,1152]
        assert result['orig']['count'][1]==len(a) and result['new']['count'][1]==len(b)
        print(name,sum(bool(s['masks']) for s in result['single']),
              *(s['seq'][-1] for s in result['joins']),ge,eq,
              result['orig']['count'][0],result['new']['count'][0])
    print('Checked',verified,'graphs,',comb(256,2),'distances each.')
    cross=0
    for names in combinations(records,2):
        r=points([read(tmp/(name+'.txt'))[0] for name in names])
        compare(r,a,b)
        v=frame(set(r['orig']['relations']),set(r['new']['relations']))
        if cross:assert v==fixed
        else:fixed=v
        cross+=1
    print(cross,'mixed pairs agree with all equations before and after.')
    check_frame(fixed)
    (tmp/'frame.json').write_text(json.dumps(fixed,separators=(',',':'))+'\n')
    print('Old positions predict new 3. Errors -1, 0, +1',*[sum(v[-1]==d for v in pred) for d in (-1,0,1)])
    (tmp/'prediction.txt').write_text(''.join(' '.join(map(str,v))+'\n' for v in pred))
    controls()

if __name__=='__main__': score(Path(sys.argv[1]),Path(sys.argv[2]))
