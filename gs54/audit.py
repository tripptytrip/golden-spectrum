"""Replay the inverse experiment using the small saved files and no other projects."""
from collections import Counter
from itertools import combinations
import json, csv
from pathlib import Path
import sys
from recover import reconstruct, lookup, rows_from_words, response_word
from incidence import basis, recover as anonymous, relative_cuts


def read(path):
    with path.open() as f:
        header,*body = csv.reader(f)
    return header,[list(map(int,row)) for row in body]


def dimension(r,m):
    # Here rows are in triples in the order reconstructed from counts.
    F=[]
    for j in range(m):
        v=[]
        for i in range(0,len(r),3):
            members=[k for k in range(3) if r[i+k]>>j&1]
            assert len(members)==1
            v.append(members[0])
        F.append(v)
    return len(basis([[(x-y)%3 for x,y in zip(a,F[0])] for a in F[1:]]))


def joint(r,ix):
    mask=sum(1<<j for j in ix)
    return sum(x&mask==mask for x in r)


def counterexample(words):
    R=rows_from_words(words[:21])
    S=R.copy()
    # The indices below use the canonical labels chosen by recover.py.
    for i,j in ((517,516),(367,366),(902,901),(1160,1158),(206,204),(60,61)):
        assert i//3==j//3 and R[i]%2==1 and R[j]%2==0
        S[i]^=1
        S[j]^=1
    assert Counter(R)!=Counter(S)
    for j in range(21):
        assert joint(R,[j])==joint(S,[j])==512
    for ix in combinations(range(21),2):
        assert joint(R,ix)==joint(S,ix)
    changed = sum(joint(R,ix)!=joint(S,ix) for ix in combinations(range(21),3))
    assert changed==69
    assert (joint(R,[0,1,3]),joint(S,[0,1,3]))==(60,61)
    assert dimension([x>>1 for x in R],20)==10
    assert (dimension(R,21),dimension(S,21))==(10,11)
    print('Control. All 210 pair counts preserved, 69 three-way counts changed.')
    print('T0, T1, T3 change from 60 to 61. Closure sizes 59049 and 177147.')


def run(folder):
    # First solve the counts-only problem, before opening anonymous rows or truth.
    _,C=read(folder/'intersections.csv')
    words,info=reconstruct(C)
    assert info['determinant']==9788159070 and info['survivors']==30
    print('Recovered from 210 off-diagonal counts.',info)
    ref,extra=read(folder/'extra.csv')
    table=lookup(words,list(map(int,ref)))
    assert len(table)==59049
    assert len({k[:-1] for k in table})<59049
    print('Distinct signatures with nine and ten references:',
          len({k[:-1] for k in table}),len(table))
    words += [table[tuple(t)] for t in extra]
    generated=rows_from_words(words)
    assert len(set(generated))==1536
    header,queries=read(folder/'queries.csv')
    assert header[1:]==ref
    preds={i:response_word(table[tuple(key)]) for i,*key in queries}
    # Now open the answers and the complete 26-test table.
    with (folder/'answers.csv').open() as f:
        next(f)
        truth={int(i):int(z,16) for i,z in csv.reader(f)}
    assert len(preds)==622 and preds==truth
    print(len(preds),'new patterns,',1536*len(preds),'individual answers, all correct.')
    obs=[int(l[::-1],2) for l in (folder/'anonymous.txt').read_text().splitlines()]
    assert sorted(obs)==sorted(generated)
    groups,cuts,result=anonymous(obs,26)
    idx={x:i for i,x in enumerate(generated)}
    masks=[]
    for g in groups:
        s={idx[obs[i]]//3 for i in g}
        assert len(s)==1
        masks.append(s.pop())
    assert len(set(masks))==512
    axes=[sum((m>>j&1)<<i for i,m in enumerate(masks)) for j in range(10)]
    assert cuts==relative_cuts(axes,512)
    print('Recovered independently from the 26 anonymous answer columns.',result)
    print('Same 512 triples and all 45 unordered axis-pair cuts.')
    counterexample(words)
    examples=json.loads((folder/'examples.json').read_text())
    for a,b,c in [('3331','5869','20235421'),('4861','10099','20699101')]:
        vals=list(zip(examples[a],examples[b],examples[c]))
        assert len(vals)==512 and all(len(set(t)) in (1,3) for t in vals)
        assert sum(i==j for i,j,k in vals)==168
    print('Both worked examples agree on all 512 triples.')


if __name__=='__main__':
    assert __debug__
    run(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'data')
