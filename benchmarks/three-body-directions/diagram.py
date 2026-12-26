"""Generate the publication diagram from the 4,096 simulated endpoints."""

import argparse
import itertools
from pathlib import Path

import numpy as np

from geometry import layers

ROOT = Path(__file__).resolve().parent


def build():
    y = np.loadtxt(ROOT / "data/example.csv", delimiter=",", skiprows=1)
    n = len(y)
    seq = np.arange(n)
    k = layers(y)[2][0].argmax()
    masks = [(seq - k) % n < n // 2, abs(np.sin(2 * np.pi * (seq + 0.5) / n)) > np.sqrt(0.5)]
    names = ["Best centred direction", "Large velocity error either way"]
    ink = "#172d3a"
    colors = ["#a0431d", "#006961"]
    page = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="594" viewBox="0 0 960 594" role="img">',
        "<title>Two measurements on one ring of starting errors</title>",
        "<desc>Each row maps the same starting offsets to their final heights. In the lower row both large positive and large negative initial velocity errors lead to high final positions.</desc>",
        '<rect width="960" height="594" fill="#f8faf8"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="' + ink + '">',
    ]

    def label(x, y, text, size=18, anchor="start", bold=400, colour=ink):
        page.append(
            f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{bold}" fill="{colour}">{text}</text>'
        )

    label(27, 32, "One bit about the starting error", 25, bold=700)
    for idx, t in enumerate(["No", "Yes"]):
        x = 772 + idx * 78
        page.append(f'<circle cx="{x}" cy="25" r="6" fill="{colors[idx]}"/>')
        label(x + 12, 32, t, 18, colour=colors[idx])
    label(
        27,
        61,
        "The ring and the curve follow the same starting angles, measured from the right.",
        17,
    )
    for row, (name, mask) in enumerate(zip(names, masks, strict=True)):
        base = 105 + row * 242
        denom = y.var(0).sum()
        value = 1 - sum(q.mean() * y[q].var(0).sum() for q in [mask, ~mask]) / denom
        label(27, base, name, 21, bold=700)
        label(930, base, f"{100 * value:.2f}% of error removed", 20, "end", 700)
        cy = base + 110
        x0, x1 = 253, 923
        page.append(f'<path d="M28 {cy}h164 M110 {cy - 80}v160" stroke="#c5d4d6"/>')
        label(110, cy - 74, "+ speed", 15, "middle")
        label(110, cy + 85, "− speed", 15, "middle")
        for tick in [-3, 0, 3, 6, 9]:
            sy = cy + 30 - 10 * tick
            page.append(f'<path d="M{x0} {sy}H{x1}" stroke="#d4dfdf"/>')
            label(x0 - 9, sy + 5, tick, 14, "end")
        label(x0, cy - 74, "Height after four periods", 16)
        for degree in [0, 90, 180, 270, 360]:
            label(x0 + (x1 - x0) * degree / 360, cy + 85, str(degree) + "°", 15, "middle")
        boundaries = np.r_[0, np.where(np.diff(mask.astype(int)) != 0)[0] + 1, n]
        for a, b in itertools.pairwise(boundaries):
            color = colors[int(mask[a])]
            phi = np.linspace(2 * np.pi * a / n, 2 * np.pi * b / n, 130)
            points = " ".join(f"{110 + 57 * np.cos(t):.2f},{cy - 57 * np.sin(t):.2f}" for t in phi)
            page.append(
                f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="11"/>'
            )
            ids = np.unique(np.r_[np.arange(a, b, 2), b - 1])
            trace = " ".join(
                f"{x0 + (x1 - x0) * (i + 0.5) / n:.2f},{cy + 30 - 10 * y[i, 0]:.2f}" for i in ids
            )
            page.append(
                f'<polyline points="{trace}" fill="none" stroke="{color}" stroke-width="3.4" stroke-linejoin="round"/>'
            )
            page.append(
                f'<rect x="{x0 + (x1 - x0) * a / n:.2f}" y="{cy + 63}" width="{(x1 - x0) * (b - a) / n:.2f}" height="3" fill="{color}"/>'
            )
        page.append(f'<circle cx="110" cy="{cy}" r="3" fill="{ink}"/>')
    label(
        27,
        576,
        "Error includes both height and velocity. Selected simulation, 4,096 starting directions.",
        16,
    )
    return "\n".join([*page, "</g></svg>"]) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    f = ROOT / "example.svg"
    if p.parse_args().write:
        f.write_text(build())
    else:
        assert f.read_text() == build()
