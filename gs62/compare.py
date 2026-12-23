"""Cross-check shared inputs and table overlap with the GS60 release."""
from pathlib import Path
import json

def table(file):
    data=json.loads(file.read_text())
    assert len(data['answers'])==402
    cols=list(zip(*data['answers'],strict=True))
    assert len(set(cols))==len(cols)
    return set(cols),{cols[i] for i in data['reference']},[{cols[i] for i in row} for row in data['panels']]

if __name__=='__main__':
    old=Path('../gs60')
    for path in ['recover.py','inputs/primes401.txt']:
        assert (old/path).read_bytes()==Path(path).read_bytes()
    new=json.loads(Path('inputs/witness833.json').read_text())
    assert new['permutation']==json.loads((old/'inputs/witness.json').read_text())['permutation']
    a,r,p=table(Path('data/observations.json'))
    b,s,q=table(Path('data/ladder.json'))
    c,t,prior=table(old/'data/observations.json')
    assert a<=b and r==s==t and len(r)==800
    assert set(map(frozenset,p))<=set(map(frozenset,q))
    print('Original decoder, 402 testing primes, 401 factors, base permutation and 800 reference columns unchanged.')
    print('Both endpoint panels are contained in the larger table.')
    print('Common target columns with original GS60 depth-831 panel',len((b-s)&prior[0]))
    print('Common target columns of the endpoint panels',len(p[0]&p[1]))
