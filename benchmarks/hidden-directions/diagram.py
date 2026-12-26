"""Generate a static scientific figure from the stored example of false agreement."""

import csv
import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent


def render():
    data = json.loads((ROOT / "data/summary.json").read_text())
    (case,) = data["wrong_agreement"]
    centre = case["centre"]
    radius = case["radius"]
    cycle = case["inferred_cycle"]
    assert sorted(cycle) == list(range(512)) and cycle[0] == 0
    steps = cycle.index(256)
    distance = min(steps, 512 - steps)
    with (ROOT / "data/views.csv").open() as f:
        records = [
            r
            for r in csv.DictReader(f)
            if r["view"] == "sitnikov"
            and int(r["centre"]) == centre
            and float(r["radius"]) == radius
        ]
    assert [int(r["matching"]) for r in records] == [511, 511, 1, 1]
    assert [int(r["height_pair"]) for r in records] == [1, 1, 0, 0]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="578" viewBox="0 0 900 578" role="img" aria-labelledby="title desc">',
        '<title id="title">The two snapshots that agree on the wrong order</title>',
        f'<desc id="desc">At one and two periods all 256 first questions separate the opposite starts. At four and eight periods just {distance} do.</desc>',
        '<rect width="900" height="578" rx="14" fill="#f5f7f5"/>',
    ]
    ink = "#122d38"
    muted = "#45616c"
    green = "#03685e"
    rust = "#a13d1b"

    def text(x, y, value, size=20, colour=ink, bold=False, centre=False):
        out.append(
            f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{colour}" text-anchor="{"middle" if centre else "start"}">{escape(str(value))}</text>'
        )

    text(32, 44, "Two known starts expose the wrong order", 29, ink, True)
    text(
        32,
        77,
        f"Centre {centre}  ·  Radius {radius:.5f}  ·  Trials 0 and 256 start at opposite height offsets.",
        18,
        muted,
    )
    for j, (seq, periods, col, d) in enumerate(
        [(list(range(512)), "1 and 2", green, 256), (cycle, "4 and 8", rust, distance)]
    ):
        y = 99 + 202 * j
        out.append(
            f'<rect x="26" y="{y}" width="848" height="188" rx="11" fill="white" stroke="#d5dfdd"/>'
        )
        text(48, y + 34, f"After {periods} periods", 22, col, True)
        text(48, y + 65, "First eight trials in the inferred order", 17, muted)
        for k, n in enumerate(seq[:8]):
            x = 48 + 61 * k
            out.append(
                f'<rect x="{x}" y="{y + 81}" rx="6" width="54" height="42" fill="{col if n in [0, 256] else "#e6eeef"}"/>'
            )
            text(x + 27, y + 109, n, 19, "white" if n in [0, 256] else ink, True, True)
        text(48, y + 159, f"Trial 256 is {d} steps from trial 0.", 19, ink, True)
        for i in range(256):
            x = 583 + (i % 32) * 8.2
            top = y + 25 + (i // 32) * 9
            out.append(
                f'<rect x="{x:.1f}" y="{top}" rx="1" width="6.5" height="7" fill="{col if i < d else "#dce4e4"}"/>'
            )
        text(713, y + 132, f"{d} / 256", 26, col, True, True)
        text(713, y + 159, "questions separate them", 17, muted, False, True)
    text(
        32,
        526,
        "Each square represents one first-layer question. Colour means opposite answers.",
        18,
        muted,
    )
    text(
        32,
        554,
        "All four snapshots produce nine layers. Only the first two get the order right.",
        18,
        ink,
        True,
    )
    return "\n".join([*out, "</svg>", ""])


if __name__ == "__main__":
    (ROOT / "opposites.svg").write_text(render())
