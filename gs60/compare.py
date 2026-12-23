"""Optional comparison with GS59, on the two saved anonymous tables."""
from pathlib import Path
import json
import sys

def read(file):
    t = json.loads(file.read_text())
    cols = list(zip(*t['answers'], strict=True))
    assert len(t['answers']) == 402 and len(set(cols)) == len(cols)
    return (set(cols), {cols[j] for j in t['reference']},
            [{cols[j] for j in row} for row in t['panels']])

old = Path(sys.argv[1])
assert (old/'recover.py').read_bytes() == Path('recover.py').read_bytes()
assert (old/'data/primes401.txt').read_bytes() == Path('inputs/primes401.txt').read_bytes()
a, refs, panels = read(Path('data/observations.json'))
b, oldrefs, _ = read(old/'data/extra401.json')
assert len(a) == 1602 and len(b) == 1203
assert refs == oldrefs and len(refs) == 800 and len(a & b) == 801
assert all(len(p & b) == 1 and not p & refs for p in panels)
assert len(set.intersection(b, *panels)) == 1
print('GS59 decoder and prime list unchanged. 800 references and one target column shared.')
print('New groups for the first panel', len(panels[0]-b), 'across the three panels', len(a-b))
