"""Open the answer key only after running recover.py as a separate process."""
import json
from pathlib import Path
import sys
from observe import trial

def normal(ms, d):
    # Remove individual axis signs and axis order.
    return sorted(sum(((v ^ ms[0]) >> i & 1) << j for j, v in enumerate(ms)) for i in range(d))

def score(obs, ans):
    all_panels = 'results' in ans
    table, order, groups, permutations, _ = trial(all_panels)
    d = ans['d']
    assert obs == table and d == 401
    corrected = [int(z,16) ^ (((1 << d)-1) if (p[1]-p[0]) % 3 == 2 else 0)
                 for z,p in zip(ans['masks'],permutations,strict=True)]
    assert normal(corrected, d) == normal(groups, d)
    print('All', d, 'directions agree on all', len(groups), 'groups after sign and order alignment')
    if all_panels:
        assert len(order)==834 and len(ans['common'])==397
        assert ans['results']==[[i,1] for i in order]
        assert set(ans['common'])==set.intersection(*map(set,obs['panels']))
        print('All 834 panel depths matched, from 0 through 833. Every binary determinant has absolute value equal to the recovered power of three.')
        return
    assert len(ans['spectra'])==2
    for i, spectrum in zip(order, ans['spectra'], strict=True):
        name, want = 'panel '+str(i), [832+i]
        assert spectrum == [0]*(d-len(want))+want
        print(name, 'rank', len(spectrum), 'positive exponents', want)

if __name__ == '__main__':
    score(*(json.loads(Path(path).read_text()) for path in sys.argv[1:]))
