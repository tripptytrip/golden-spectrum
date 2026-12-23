"""Read GS62's answers as partitions, with no reference markers."""
from math import isqrt
from itertools import combinations,permutations,product
from collections import Counter
from pathlib import Path
import json
from subprocess import run
import sys
from blind import encode
from observe import hidden,verify
from design import catalogue
from recover import bits,add,pm,axes
from joint import project,summary,det3


def find_path(parts,candidates):
    cols=[bits(map(int,c[1:])) for c in parts]
    def unpack(id):
        i=(1+isqrt(1+4*id))//2
        j=(id-i*(i-1))//2
        assert 0<=j<i<len(parts)
        return i,j,add(cols[i],pm(cols[j],1-2*(id&1)))
    circuits=set()
    for line in candidates.splitlines():
        first,second=map(int,line.split())
        i,j,u=unpack(first)
        k,l,v=unpack(second)
        if u==v or u==v[::-1]:
            circuit=frozenset((i,j,k,l))
            assert len(circuit)==4
            circuits.add(circuit)
    count=Counter(i for c in circuits for i in c)
    print("Exact four-term circuits",len(circuits),"groups",len(count),"largest degrees",sorted(count.values(),reverse=True)[:3])
    centre,=[i for i,d in count.items() if d==len(circuits)]
    assert all(n<=2 for i,n in count.items() if i!=centre)
    chain={r-{centre} for r in circuits}
    end=next(r for r in chain if sum(count[i]==1 for i in r)==2)
    while chain:
        chain.remove(end)
        if chain:
            end,=[r for r in chain if r & end and len(r & end)==1]
    return sorted(count)



def finish(blocks,reference,parts):
    words=[''.join(v) for v in zip(*parts)]
    masks,n,_=axes(dict(reference=reference,answers=words))
    common=sorted(set.intersection(*map(set,blocks)))
    fixed=set(common)
    tails=[[j for j in panel if j not in fixed] for panel in blocks]
    res,scale=project(masks,common,n)
    assert scale%3
    residuals=[res(j) for j in range(len(parts))]
    exponents=[]
    for ids in tails:
        depth,rest=summary([residuals[j] for j in ids],scale)
        assert rest==1
        exponents.append(depth)
    depth=max(exponents)
    q=3**depth
    anchor=masks[common[0]]
    end=tails[exponents.index(depth)]
    for triple in combinations(end,3):
        a,b,c=[residuals[j] for j in triple]
        coef=[(-1)**(i+1)*det3(*(r[:i]+r[i+1:] for r in (a,b,c))) for i in range(4)]
        if any(t%3 for t in coef):break
    else:raise ValueError("Need one nonunit invariant")
    values=[(1-2*((mask^anchor)>>(n-1)))*sum(v*w for v,w in zip(row,coef))%q
            for mask,row in zip(masks,residuals)]
    assert any(v%3 for v in values)
    assert not any(values[i] for i in blocks[exponents.index(depth)])
    def height(x):
        if x==0:return depth
        e=0
        while x%3==0:
            x//=3
            e+=1
        return e
    orders=Counter(height(x) for x in values)
    print('Individual order counts',sorted(orders.items()))
    # Ask which small integer combinations of the first two unordered
    # quartets can be a unit and its triple. Zero entries are allowed.
    def candidates(e):
        xs=[values[j] for j in tails[exponents.index(e)]]
        out={}
        for w in product(range(-8,9),repeat=4):
            y=sum(x*t for x,t in zip(xs,w))%q
            assert y not in out
            out[y]=w
        return out
    first,second=candidates(0),candidates(1)
    choices=[t for t in first if t%3 and 3*t%q in second]
    assert len(choices)==2 and sum(choices)==q
    unit=min(choices)
    profile=sorted(map(abs,first[unit]))
    assert profile==sorted(map(abs,second[3*unit%q]))==[1,2,4,8]
    print("Two initial quartets.",len(first),"vectors per quartet,",len(choices),"opposite solutions.")
    print("Least maximum coefficient",max(profile),"absolute weights",*profile)
    orders=[tuple(v*s for v,s in zip(w,sg))
            for w in permutations(profile) for sg in product((1,-1),repeat=4)]
    # Recover all later depths and orderings again using only the top
    # coordinate, recovered unit, and anonymous quartets.
    wanted={unit*3**j%q:j for j in range(depth)}
    assert len(wanted)==depth
    decoded=[]
    certificate={}
    inv=pow(unit,-1,q)
    for ids in tails:
        xs=[values[j] for j in ids]
        if not any(xs):
            decoded.append(depth)
            continue
        results=[sum(x*t for x,t in zip(xs,w))%q for w in orders]
        found=[(wanted[t],w) for w,t in zip(orders,results) if t in wanted]
        assert len(found)==1
        j,w=found[0]
        decoded.append(j)
        coords=[v*inv%q for v in xs]
        assert sum(a*b for a,b in zip(w,coords))%q==3**j
        certificate[j]=[ids,w,list(map(str,coords))]
    assert decoded==exponents
    print("Unordered panels",len(tails),"depths",min(exponents),"through",max(exponents))
    print(depth,"unique signed orderings at one common scale. Top quartet vanishes.")
    return exponents,values,[certificate[j] for j in range(depth)]


def main(binary,full):
    root=Path('inputs')
    data,order,groups,perms,qs=hidden(root,401,catalogue(root))
    parts=encode(data['answers'])
    candidates=run([binary],input='\n'.join(parts)+'\n',text=True,capture_output=True,check=True)
    reference=find_path(parts,candidates.stdout)
    depths,x,certificate=finish(data['panels'],reference,parts)
    # Start independent scoring.
    assert depths==order and reference==data['reference']
    from truth import authority
    dot=authority()
    q=3**max(depths)
    expected=[]
    move=sum(1<<j for j in range(1,400,2))
    for i,r in enumerate(groups):
        name=next(int(w[i]) for w in data['answers'] if w[i]!=data['answers'][0][i])
        slope=perms[i].index(name)-perms[i].index(int(data['answers'][0][i]))
        expected.append(dot(r^move)*(1 if slope%3==1 else -1)%q)
    j=next(j for j,t in enumerate(expected) if t%3)
    unit=pow(expected[j],-1,q)*x[j]%q
    assert unit%3 and all((a*unit-b)%q==0 for a,b in zip(expected,x,strict=True))
    print(len(x),'anonymous groups. All values agree up to one unit modulo 3^833.')
    if '--export' in sys.argv:
        Path(sys.argv[sys.argv.index('--export')+1]).write_text(json.dumps(certificate,separators=(',',':'))+'\n')
    if full:verify(root,401,data,groups,perms,qs)


if __name__=='__main__':
    main(sys.argv[1],'--full' in sys.argv)
