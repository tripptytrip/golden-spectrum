"""Observe both choices at each of 399 rows. The row identity proves all mixtures."""
from design import construction
from observe import hidden,verify
from recover import axes
from score import normal
from pathlib import Path
import json
import sys

def source():
    root = Path('inputs')
    p = [0]+construction(root)
    q = p[:2]+[x ^ ((1 << 400)-1) for x in p[2:]]
    assert len(set(p+q)) == 800
    table, _, groups, perms, qs = hidden(root, 401, [p,q])
    assert len(groups) == 1600
    return table,groups,perms,qs

def identify(obs):
    # This stage uses only the anonymous table. Canonicalize group orientations.
    masks,d,anchor = axes(obs)
    assert d == 401
    ts = [set(p) for p in obs['panels']]
    pair = sorted(ts[0] & ts[1])
    assert len(pair) == 2
    def orient(x):
        return x ^ ((1 << d)-1) if x.bit_count() > d//2 else x
    axis = orient(masks[pair[0]] ^ masks[pair[1]])
    assert axis.bit_count() == 1
    others = set.union(*ts)-set(pair)
    index = {orient(masks[i]):i for i in others}
    assert len(index) == len(others) == 798
    mates = {i:index[orient(masks[i] ^ axis)] for i in others}
    assert all(mates[i] in ts[1] and mates[mates[i]] == i for i in ts[0]-set(pair))
    return masks

if __name__ == '__main__':
    out = Path(sys.argv[1])
    if '--generate' in sys.argv:
        obs,groups,perms,qs = source()
        out.write_text(json.dumps(obs,separators=(',',':'))+'\n')
        if '--full' in sys.argv:
            verify(Path('inputs'),401,obs,groups,perms,qs)
    else:
        data = json.loads(out.read_text())
        masks = identify(data)
        obs,groups,perms,_ = source()
        assert data == obs
        corrected = [x ^ (((1 << 401)-1) if (p[1]-p[0])%3 == 2 else 0)
                     for x,p in zip(masks,perms,strict=True)]
        assert normal(corrected,401) == normal(groups,401)
        first = json.loads(Path('data/observations.json').read_text())
        def columns(tab,indices):
            cols = list(zip(*tab['answers'],strict=True))
            return {cols[j] for j in indices}
        shared = columns(first,first['panels'][0])
        assert any(columns(data,p) == shared for p in data['panels'])
        assert columns(first,first['reference']) == columns(data,data['reference'])
        assert len(columns(first,range(1602)) | columns(data,range(1600))) == 2001
        print('Recovered one anchor pair and 399 disjoint pairs on one axis.')
        print('All signs agree. One endpoint is the depth-831 panel. The 2^399 choices follow by row addition.')
        print('Across both tables there are 2001 distinct groups and', 3*2001*402,'distinct yes/no checks.')
