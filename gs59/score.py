"""Open the labels only after saving the answer. Check geometry and all spectra."""
from itertools import product
import sys,json
from pathlib import Path
from hide import sizes,construct,targets
from recover import axes

def check(root,d,guess):
    saved=json.loads((root/f'blind{d}.json').read_text())
    obs,key=construct(root,d)
    assert saved==obs
    result=json.loads(guess.read_text())
    assert result['d']==d and key['groups'][result['anchor']]==0
    truth=key['groups']
    recovered=[int(x,16) for x in result['masks']]
    assert len(recovered)==len(truth)
    # Undo only the member reflection, then compare columns up to sign and order.
    slopes=[(p[1]-p[0])%3 for p in key['labels']]
    def norm(rows):
        rows=[z^rows[0] for z in rows]
        return sorted(sum(((x>>j)&1)<<i for i,x in enumerate(rows)) for j in range(d))
    assert norm(truth)==norm([v if s==1 else ((1<<d)-1)^v for s,v in zip(slopes,recovered)])
    expected={k:([0]*(d-1) if e is None else [0]*(d-len(e))+e)
              for k,_,e in targets(d)}
    assert len(result['spectra'])==len(expected)
    for name,val0 in zip(key['names'],result['spectra']):
        assert val0==expected[name], (name,val0)
    try:axes(dict(obs,answers=obs['answers'][:-1]))
    except ValueError as exc:assert str(exc)=='too few observations'
    else:raise AssertionError('accepted rank shortfall')
    try:axes(dict(obs,answers=obs['answers'][:-1]+obs['answers'][:1]))
    except ValueError as exc:assert str(exc)=='rank shortfall'
    else:raise AssertionError('accepted duplicate test')
    print(d,'directions',len(truth),'groups',len(expected),'panels, largest depth',max(map(max,result['spectra'])),'both rank controls passed')
    if d<=9:
        indices=obs['reference']
        covered=[0]*len(indices)
        complete=0
        for x in product(range(3),repeat=d):
            if not any(x) or next(v for v in x if v)!=1:continue
            zero=[k for k,i in enumerate(indices) if sum(v*(1-2*((truth[i]>>j)&1)) for j,v in enumerate(x))%3==0]
            if len(zero)==1:covered[zero[0]]+=1
            if not zero:complete+=1
        assert complete==d and min(covered)>0
        print('  projective full-support forms',complete,'after dropping one reference',complete+min(covered),'to',complete+max(covered))
    return len(expected)

if __name__=='__main__':
    root=Path(sys.argv[1])
    out=Path(sys.argv[2])
    print(sum(check(root,d,out/f'out{d}') for d in sizes),'target panels recovered')
