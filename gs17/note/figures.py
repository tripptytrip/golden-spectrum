"""Vector plates for the research note. Run from gs17 by note/build.sh."""
import cairo
import csv
import sys
from pathlib import Path
from itertools import combinations

out = Path(sys.argv[1])
ink, teal, amber, plum, grey, paper = '143637', '006C66', 'AD4818', '624398', 'B1C7C3', 'FFFFFF'
tones = [teal, amber, plum]
tints = ['DDF4ED', 'FFEBDB', 'EFE7F9']


def rgb(col):
    return tuple(int(col[j:j+2], 16) / 255 for j in (0, 2, 4))


def plate(label, height):
    global g, surface
    surface = cairo.PDFSurface(str(out/(label+'.pdf')), 470, height)
    surface.set_metadata(cairo.PDF_METADATA_CREATE_DATE, '2026-12-21T00:00:00Z')
    g = cairo.Context(surface)
    g.set_line_cap(cairo.LINE_CAP_ROUND)


def text(x, y, label, size=10, color=ink, bold=True):
    g.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    g.set_font_size(size)
    g.set_source_rgb(*rgb(color))
    dx, dy, w, h, *_ = g.text_extents(str(label))
    g.move_to(x-dx-w/2, y-dy-h/2)
    g.show_text(str(label))


def edge(p, q, color=grey, width=1.1, dash=()):
    g.set_dash(dash)
    g.move_to(*p)
    g.line_to(*q)
    g.set_source_rgb(*rgb(color))
    g.set_line_width(width)
    g.stroke()
    g.set_dash(())


def dot(p, r, col, back, label=None, size=9):
    g.arc(*p, r, 0, 6.28318530718)
    g.set_source_rgb(*rgb(back))
    g.fill_preserve()
    g.set_line_width(1.2)
    g.set_source_rgb(*rgb(col))
    g.stroke()
    if label is not None:
        text(*p, label, size, ink)


plate('plane', 134)
with open('correspondence.csv') as f:
    rows = list(csv.DictReader(f))
for d in range(4):
    cx = 58 + d*118
    text(cx, 9, ['Rows', 'Columns', 'Difference', 'Sum'][d], 10)
    pos = [(cx+(j%3-1)*31, 68+(j//3-1)*31) for j in range(9)]
    dx, dy = [(1, 0), (0, 1), (1, 1), (-1, 1)][d]
    for j, r in enumerate(rows[3*d:3*d+3]):
        for k in 'abc':
            pt = pos[int(r['atlas_'+k])]
            x, y = pt
            edge((x-15.5*dx, y-15.5*dy), (x+15.5*dx, y+15.5*dy), tones[j], 1.8)
            dot(pt, 10, tones[j], tints[j], r['GS16_'+k], 10)
    text(cx, 126, 'Atlas blocks '+['9–11','0–2','3–5','6–8'][d], 8.6, ink, False)
surface.finish()


def cube(cx, cy, parity=None):
    # Each edge in the cube flips exactly one of the three bits.
    pos = [(cx-81+110*(n>>2)+52*(n&1), cy-35+108*((n>>1)&1)-38*(n&1)) for n in range(8)]
    for i, j in combinations(range(8), 2):
        if (i^j).bit_count() == 1:
            edge(pos[i], pos[j], grey if parity is not None else teal, 1.7)
    selected = [i for i in range(8) if i.bit_count()%2 == parity]
    for i, j in combinations(selected, 2):
        edge(pos[i], pos[j], tones[parity], 2.1)
    for i, p in enumerate(pos):
        k = i.bit_count()%2
        if parity is not None and i not in selected:
            dot(p, 3.5, grey, paper)
        else:
            dot(p, 13.5, tones[k], tints[k], format(i, '03b'), 9)


plate('tetra', 202)
for i, x in enumerate([114, 356]):
    cube(x, 90, i)
    text(x, 193, '372,121    /    '+['No','Yes'][i], 10, tones[i])
surface.finish()

plate('solids', 211)
pos = [(111, 16), (111, 164), (24, 74), (198, 106), (136, 60), (86, 120)]
for i, j in combinations(range(6), 2):
    if i//2 != j//2:
        edge(pos[i], pos[j], grey, 1.4)
for k, (i, j) in enumerate([(0,2), (1,4), (3,5)]):
    edge(pos[i], pos[j], paper, 7)
    edge(pos[i], pos[j], tones[k], 3)
    for a in (i, j):
        dot(pos[a], 12, tones[k], tints[k], (12,13,14,15,16,18)[a], 10)
cube(356, 90)
text(111, 195, 'Six tests   /   pairing 000')
text(356, 195, 'Eight pairings   /   two parities')
surface.finish()
