"""Keep just the first anonymous target panel and the references."""
import json
import sys
from pathlib import Path

def restrict(t):
    refs, panel = t['reference'], t['panels'][0]
    keep = sorted(set(refs) | set(panel))
    assert len(keep) == 1201
    inv = {j:i for i,j in enumerate(keep)}
    return dict(answers=[''.join(row[i] for i in keep) for row in t['answers']],
                reference=[inv[i] for i in refs], panels=[[inv[i] for i in panel]])

if __name__ == '__main__':
    if sys.argv[1] == '--check':
        ans = json.loads(Path(sys.argv[2]).read_text())
        assert len(ans['masks']) == 1201 and ans['spectra'] == [[0]*400+[831]]
        print('One target alone with references. 402 by 1201, rank 401, depth 831.')
    else:
        t = restrict(json.loads(Path(sys.argv[1]).read_text()))
        Path(sys.argv[2]).write_text(json.dumps(t, separators=(',', ':'))+'\n')
