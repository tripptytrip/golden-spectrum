"""Run the inverse calculations with no catalogue coordinates or prime values.
Only after fitting, compare against the row key and open the reserved patterns.
"""
from pathlib import Path
from itertools import combinations
from random import Random
import gzip,json,sys
from geometry import half_method,sparse_method,frame
from four import four_method
from members import align,is_word,contains


def load(folder,key):
    with gzip.open(folder/f'{key}.txt.gz','rt') as f:
        return [int(line,16) for line in f]


def check_span(groups,labels,order):
    """Compare all generated words algebraically in catalogue coordinates."""
    n=len(groups)
    d=n.bit_length()
    addr={v:i for i,g in enumerate(groups) for v in g}
    x=[addr[order[3*j]] for j in range(n)]
    assert len(set(x))==n
    assert all(addr[order[3*j+u]]==x[j] for j in range(n) for u in (1,2))
    # Translate reconstructed signs and label origin back to the true members.
    zero=[]; inv=[]
    for j in range(n):
        a,b,c=(labels[h] for h in order[3*j:3*j+3])
        assert {a,b,c}=={0,1,2}
        inv.append((b-a)%3) # nonzero scalars invert themselves
        zero.append((-a*inv[-1])%3)
    signs=[[(1-2*((j>>k)&1))*s%3 for j,s in zip(x,inv)] for k in range(d)]
    assert is_word(zero) and all(is_word(z) for z in signs)
    # Each sign product defines a partition. Canonicalise its two sides.
    def cuts(S):
        return {min(z,(1<<n)-1-z) for a,b in combinations(S,2)
                for z in [sum((u!=v)<<i for i,(u,v) in enumerate(zip(a,b)))]}
    true=[[(j>>k)&1 for j in range(n)] for k in range(d)]
    assert cuts(true)==cuts(signs) and len(cuts(signs))==d*(d-1)//2
    return len(cuts(signs))


def threshold(cols,primes,groups,order,rank_end):
    # This test looks for indistinguishable rows, independent of the model.
    words=[0]*len(order)
    def add(c):
        for j,i in enumerate(order):
            words[j]=2*words[j]+((c>>i)&1)
    for c in cols[:rank_end]:add(c)
    bad=[(i,j) for i,j in combinations(range(len(order)),2) if words[i]==words[j]]
    assert len(bad)>0
    add(cols[rank_end])
    assert len(set(words))==len(order)
    a,b=bad[-1]
    assert a//3==b//3
    # A local transposition in one triple changes some valid old response.
    n=len(groups)
    changed=[a%3]*n
    assert is_word(changed)
    changed[a//3]=b%3
    assert not is_word(changed)
    return dict(first_possible=primes[rank_end],last_ties=[[i+1,j+1] for i,j in bad],
         final_bits=[(cols[rank_end]>>order[i])&1 for i in (a,b)])


def study(folder,d,kind,controls=True):
    n=1<<(d-1)
    key=f'{kind}{d}'
    cols=load(folder,key)
    assert all(c.bit_length()<=3*n and c.bit_count() not in (0,n,3*n) for c in cols)
    method={'early':half_method,'sparse':sparse_method,'four':four_method}[kind]
    groups,graph,info=method(n,cols)
    ordered=frame(groups,graph)
    labels,stats=align(ordered,cols)
    assert labels is not None and stats['dimension']==d+1
    # The next files are opened only for reporting and evaluation.
    primes=list(map(int,(folder/f'{key}.primes').read_text().split()))
    assert primes==sorted(set(primes)) and len(primes)==len(cols)
    order=list(map(int,(folder/f'key{d}.txt').read_text().split()))
    assert sorted(order)==list(range(3*n))
    cuts=check_span(ordered,labels,order)
    end=stats['rank_steps'][-1][0]
    if kind=='early':
        assert info['half_basis'][-1]<=end and info['translation_steps'][-1][0]<=end
        info.update(threshold(cols,primes,ordered,order,end))
        info['half_basis']=[primes[i] for i in info['half_basis']]
        info['translation_steps']=[[primes[i],v] for i,v in info['translation_steps']]
    stats['rank_steps']=[[primes[i],v] for i,v in stats['rank_steps']]
    out=dict(observations=len(cols),different=len(set(cols)),largest_prime=primes[-1],
             largest_set=max(map(int.bit_count,cols)),triples=n,axes=d,sign_cuts=cuts,
             possible_complete=3**d,**info,**stats)
    if d>=8:
        reserved=load(folder,'reserved'+str(d))
        assert len(set(reserved))==len(reserved)
        assert all(c.bit_count()==n and contains(ordered,labels,c) for c in reserved)
        out['withheld_distinct']=len(reserved)
        if controls:
            rng=Random(55200+d)
            passed=sum(contains(ordered,labels,sum(1<<rng.choice(g) for g in ordered))
                       for _ in reserved)
            out['random_accepted']=passed
            assert passed==0
    return key,out


def run(folder):
    return dict(study(folder,d,kind) for d in (10,8,5,6)
                for kind in (('early','sparse') if d>=8 else ('four',)))


if __name__=='__main__':
    assert __debug__
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('data')
    print(json.dumps(run(folder),indent=2))
