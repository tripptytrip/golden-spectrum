"""Build the offline demonstration from the same matrices as the proof checks."""
import json
import sys
from pathlib import Path
from doubling import make, by_fours, sign_rows, ordinary, wide
from checks import certify


def entry(b):
    certify(b)
    return dict(rows=sign_rows(b), w=b.weights, fixed=b.fixed)


def build(path):
    cases = {str(n):entry(by_fours(n) if n in (12,20) else make(n))
             for n in (8,12,16,20,32,64,128,256)}
    for kind in ("repeat","larger"):
        cases[kind] = entry(make(16,kind))
    data = dict(examples=cases,F=wide(16),G=ordinary(16))
    page = Path("viewer.in").read_text().replace("@@DATA@@",json.dumps(data,separators=(",",":")))
    path.write_text(page)


if __name__=="__main__":
    build(Path(sys.argv[1]))
