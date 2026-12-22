"""Verify the highlighted examples and build the README diagram from the replay log."""
from pathlib import Path
import csv
import sys

root = Path(__file__).resolve().parent
data = root / "gs57" / "data"
p4, p16 = 101_346_499, 514_711


def examples():
    rows = {}
    for line in (data / "example.txt").read_text().splitlines():
        if 'accepted zero-based rows' in line:
            key, values = line.split('accepted zero-based rows')
            rows[int(key.split()[1])] = [int(x) for x in values.split()]

    with (data / 'words.csv').open() as file:
        words = {(int(r['d']), int(r['code'])): int(r['first']) for r in csv.DictReader(file)}
    assert len(words) == sum(3**d for d in range(5,9)) == 9720 and min(words.values()) > 0
    assert words[(5, 3**4 + 3**3)] == p16
    four = [list(map(int, r.split())) for r in (data / 'four.txt').read_text().splitlines()]
    assert [p4] + rows[p4] in four
    members = [(2 - 2*(x & 1) - 2*((x >> 1) & 1)) % 3 for x in range(16)]
    expected = [3*g+u for g,u in enumerate(members)]
    assert rows[p16] == rows[36_937_981] == expected
    assert rows[3_983_869] == [3*g+(-u)%3 for g,u in enumerate(members)]
    assert rows[p4] == expected[:4] == [2,3,6,10]
    return [rows[p4], rows[p16]]


def render():
    rows = examples()
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 952 206" role="img" aria-labelledby="title desc">',
        '<title id="title">The same four choices in two prime tests</title>',
        '<desc id="desc">The first prime accepts members 2, 0, 0 and 1, then misses twelve groups. The second repeats those choices over sixteen groups.</desc>',
        '<rect width="952" height="206" rx="14" fill="#f2f6f3"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#113c3d">',
        '<text x="22" y="36" font-size="15" font-weight="bold">Testing prime</text>',
        '<text x="210" y="36" font-size="15" font-weight="bold">Member selected in each group</text>',
    ]
    for j in range(16):
        x = 210 + 44*j + 6*(j//4)
        out.append(f'<text x="{x+20}" y="65" font-size="14" text-anchor="middle">{j}</text>')
    for i, (prime, ids) in enumerate(zip((p4,p16),rows)):
        y = 76 + 58*i
        out.append(f'<text x="22" y="{y+29}" font-size="23" font-weight="bold">{prime:,}</text>')
        chosen = {k//3:k%3 for k in ids}
        for j in range(16):
            x = 210 + 44*j + 6*(j//4)
            val = chosen.get(j,'–')
            bg = '#dfe9e6' if j not in chosen else '#00645e' if j < 4 else '#346374'
            fg = '#466663' if j not in chosen else '#fff'
            out.append(f'<rect x="{x}" y="{y}" width="40" height="46" rx="6" fill="{bg}"/>')
            out.append(f'<text x="{x+20}" y="{y+31}" font-size="22" font-weight="bold" text-anchor="middle" fill="{fg}">{val}</text>')
    out.append('</g></svg>')
    return '\n'.join(out)+'\n'


if __name__ == "__main__":
    picture = root / 'witnesses.svg'
    svg = render()
    if sys.argv[1:] == ['--build']:
        picture.write_text(svg)
    elif sys.argv[1:]:
        raise SystemExit('Usage: python3 check_witnesses.py [--build]')
    assert picture.read_text() == svg
    print('GS57 first witnesses, four example rows and README diagram agree.')
