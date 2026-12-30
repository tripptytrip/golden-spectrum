"""Compare certificate tables in the TeX source, or in the rendered PDF."""
import csv
from pathlib import Path
import subprocess
import sys


def rows(file):
    with Path(file).open() as f:
        return list(csv.reader(f))[1:]


def check(contains):
    for r in rows('primes.csv'):
        assert contains(r), r
    d = rows('distances.csv')
    assert contains(['Distance']+[r[0] for r in d])
    assert contains(['Pairs']+[format(int(r[1]), ',') for r in d])
    layers = rows('layers.csv')
    for t, a, b, c, b0, b1, b2, b3, total in layers:
        if t == '8' and a != '0':
            assert contains([a+b+c, b1, b2]), (a, b, c)
    nine = [r for r in layers if r[0] == '9']
    for seq in [nine[:6], nine[6:]]:
        assert contains(['Shape']+[''.join(r[1:4]) for r in seq])
        assert contains(['Contribution']+[r[-1] for r in seq])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Disable Python optimization to perform checks')
    src = Path('note/optimal.tex').read_text()
    for cmd in [r'\sh', r'\textbf', '{', '}']:
        src = src.replace(cmd, '')
    check(lambda r: ' & '.join(r).replace(' ', '') in src.replace(' ', ''))
    print('TeX prime, layer and distance tables agree with the calculated data.')
    if len(sys.argv) == 2:
        text = subprocess.check_output(['pdftotext', '-layout', sys.argv[1], '-']).decode()
        assert text.count('\f') == 8
        lines = [' '.join(line.split()) for line in text.splitlines()]
        check(lambda r: any(line.endswith(' '.join(r)) for line in lines))
        print('The eight-page PDF contains the same prime, layer and distance tables.')
