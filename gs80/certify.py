"""Follow-up. Certificates without a promise that a second table exists."""
from itertools import combinations,product
from collections import Counter
from pathlib import Path
from audit import archive,case,histogram,signed
import json,sys

def neighbour(shared,missing,move):
    # Construct an alternative table for each necessary read. Slices have
    # first/last columns 00, 10 and 01. Indices 0,...,4 name the middle pairs.
    rows=[]
    for j,(a,b) in enumerate(['00','10','01']):
        for x in product((0,1),repeat=4):
            p=sum(x)%2
            if shared==0:
                # Move just one discordance from the 00 slice to 10 or 01.
                z=(p,p^(j==move))
            else:
                # Both other slices have the same four ordinary repeated bits.
                # The remaining two bits are complementary between these slices.
                if j==shared:z=(p,p)
                else:
                    z=(p,x[0]^x[1])
                    if j!=0:z=tuple(1-q for q in z)
            bits=[str(u)+str(u^(j==shared)) for u in x]
            bits.insert(missing,''.join(map(str,z)))
            rows.append(a+''.join(bits)+b)
    return rows

def readout(rows):
    data=archive(rows)
    return {g:signed(histogram(data,12,g)) for n in range(1,4) for g in combinations(range(1,13),n)}

def test(count):
    # Canonical target orientation. Only the ten triples listed by the gate.
    # One full signed sum per probe. A certificate for a claimed branch can
    # instead request just the equality to the predicted sum.
    pairs=list(range(2,12,2))
    log=[]
    def ask(e,j):
        g=tuple(sorted((e,j,j+1)))
        log.append(g)
        return count[g]
    def check(e):
        return all(ask(e,i)==336 for i in pairs[1:])
    x=ask(1,2)
    if x==336:return (1 if check(1) else None),log
    if x!=-112:return None,log
    y=ask(12,2)
    if y==336:return (2 if check(12) else None),log
    if y!=-112:return None,log
    fine=all(ask(e,i)==-112 for e in [1,12] for i in pairs[1:])
    return (0 if fine else None),log

def verify(out):
    evidence=[]
    for shared in range(3):
        key=str(shared)+'0'
        raw=readout(next(case(key)))
        answer,path=test(raw)
        assert answer==shared
        targets=set()
        for move in ([1,2] if shared==0 else [0]):
            for j in range(5):
                rows=neighbour(shared,j,move)
                assert len(rows)==48
                fresh=readout(rows)
                assert test(fresh)[0] is None
                diffs=sorted(k for k in raw if raw[k]!=fresh[k])
                ends=[(1,12)[move-1]] if not shared else [1,12]
                expected=sorted(tuple(sorted((e,2*j+2,2*j+3))) for e in ends)
                assert diffs==expected and not targets.intersection(diffs)
                targets.update(diffs)
                evidence.append(dict(shared=shared,move=move,missing=j,rows=rows,
                                      changes=[[g,raw[g],fresh[g]] for g in diffs]))
        for extra in '01':
            for rows in case(str(shared)+extra):
                assert readout(rows)==raw
        size=10 if not shared else 5
        assert size==len(targets)//(1 if not shared else 2)
        print('Shared slice',shared,'per-case lower bound',size,'adaptive length',len(path),
              'disjoint alternatives',size)
    print('Valid histories checked',12,'outside alternatives',len(evidence))
    (out/'counterexamples.json').write_text(json.dumps(evidence,separators=(',',':'))+'\n')

if __name__=='__main__':verify(Path(sys.argv[1]))
