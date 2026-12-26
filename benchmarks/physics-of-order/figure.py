"""Scientific figure from a previously highlighted centre, plus aggregate sampling counts."""

import json
from xml.sax.saxutils import escape

import numpy as np

from compare import Observer
from physics import ROOT, cubic, panel, reduce, simulate


def draw():
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="672" viewBox="0 0 960 672" role="img" aria-labelledby="title desc">',
        '<title id="title">A curved ring can give a convincing wrong order</title>',
        '<desc id="desc">Centre 183 is shown after one and four binary periods in linearised coordinates. Opposite sides of the starting ring run very close together after four periods. In the new test, 485 orders remained correct at all three resolutions. More measurements exposed incomplete orders.</desc>',
        '<rect width="960" height="672" rx="14" fill="#f7f9f9"/>',
    ]
    ink = "#16313b"
    teal = "#006d62"
    rust = "#b84222"
    grey = "#d3dfe4"
    muted = "#48636d"

    def text(x, y, label, size=18, colour=ink, bold=False, centre=False):
        out.append(
            f'<text x="{x}" y="{y}" fill="{colour}" font-family="DejaVu Sans, sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{"middle" if centre else "start"}">{escape(str(label))}</text>'
        )

    text(32, 43, "When two sides of a ring come close", 29, ink, True)
    text(
        32,
        74,
        "Centre 183  ·  Initial radius 0.00001  ·  The same 512 starts at two deadlines",
        19,
        muted,
    )
    g, rr, n = panel("old")
    grid = g[183:184]
    y = simulate.sitnikov(4096, n, 1, grid, rr[:1], until=4)[3][0, 0]
    raw = cubic(grid, jobs=1)[0]
    obs = Observer()
    a = reduce(raw[2])[0]
    direction = np.array([np.cos(a), np.sin(a)])
    normal = np.array([-direction[1], direction[0]])
    start = np.column_stack(
        [np.cos(2 * np.pi * np.arange(n) / n), np.sin(2 * np.pi * np.arange(n) / n)]
    )
    for j, t in enumerate([0, 2]):
        centre = 248 + 465 * j
        out.append(
            f'<rect x="{centre - 218}" y="93" width="436" height="260" rx="9" fill="white" stroke="{grey}"/>'
        )
        z = np.linalg.solve(raw[t, 2:6].reshape(2, 2), (y[t] - raw[t, :2]).T).T / rr[0]
        x = z @ direction
        v = z @ normal
        assert obs.kind(y[t])[0] == 2 * j
        text(
            centre,
            124,
            ["1 period · original order", "4 periods · wrong order"][j],
            21,
            ink,
            True,
            True,
        )
        x1 = centre + (x - (x.min() + x.max()) / 2) * (180 if j == 0 else 370) / np.ptp(x)
        y1 = 332 - (v - v.min()) * 180 / np.ptp(v)
        for k in range(n):
            col = teal if start[k] @ normal > 0 else rust
            out.append(f'<circle cx="{x1[k]:.2f}" cy="{y1[k]:.2f}" r="1.55" fill="{col}"/>')
    text(
        32,
        383,
        "Colour marks the two sides at the start. Linear stretch is removed in both panels.",
        18,
        muted,
    )
    text(32, 408, "The right panel compresses the vertical scale to show the bend.", 18, muted)
    text(32, 452, "Same 1,536 new physical settings at each resolution", 23, ink, True)
    stats = json.loads((ROOT / "data/summary.json").read_text())["models"]
    for j, n in enumerate([128, 256, 512]):
        vals = stats[f"new_{n}"]["actual"]
        ypos = 472 + 43 * j
        text(32, ypos + 25, f"{n} starts", 18)
        x = 163
        for v, col, fg in zip(vals, [teal, grey, rust], ["white", ink, "white"], strict=True):
            w = v * 760 / 1536
            out.append(f'<rect x="{x:.2f}" y="{ypos}" width="{w:.2f}" height="35" fill="{col}"/>')
            text(x + w / 2, ypos + 24, v, 18, fg, True, True)
            x += w
    for x, col, label in [
        (163, teal, "Original"),
        (376, grey, "Incomplete"),
        (635, rust, "Complete but wrong"),
    ]:
        out.append(f'<rect x="{x}" y="621" width="17" height="17" rx="2" fill="{col}"/>')
        text(x + 26, 636, label, 18, ink)
    return "\n".join([*out, "</svg>", ""])


if __name__ == "__main__":
    (ROOT / "sampling.svg").write_text(draw())
