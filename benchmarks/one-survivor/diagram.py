"""A small exact example of asking the same question at another depth."""

from pathlib import Path
from xml.sax.saxutils import escape

from geometry import ranks

ROOT = Path(__file__).resolve().parent


def figure():
    c = [i // 2 if i % 2 == 0 else 15 - i // 2 for i in range(16)]
    r = ranks(c)
    ink = "#112f3b"
    pale = "#dfe6eb"
    teal = "#00685f"
    text2 = "#415865"
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="896" height="536" viewBox="0 0 896 536" role="img" aria-labelledby="title desc">',
        '<title id="title">One order, three half-circle questions</title>',
        '<desc id="desc">On sixteen original states, three reconstructed halves produce runs of eight, runs of four, or uneven runs, depending on the starting rank. The last column wraps back to the first.</desc>',
        '<rect width="896" height="536" rx="12" fill="#f7f9f9"/>',
    ]

    def text(x, y, value, size=18, colour=ink, bold=False, center=False):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-family="DejaVu Sans, sans-serif" font-weight="{700 if bold else 400}" fill="{colour}" text-anchor="{"middle" if center else "start"}">{escape(str(value))}</text>'
        )

    text(28, 44, "Where does the question go?", 29, ink, True)
    text(28, 78, "Read across in the original order. The last column joins the first.", 21, text2)
    text(28, 117, "State", 17, text2, True)
    text(28, 151, "New rank", 17, text2, True)

    def x(i):
        return 152 + 45 * i

    for i, k in enumerate(r):
        text(x(i) + 21, 117, i, 19, ink, True, True)
        text(x(i) + 21, 151, k, 18, text2, False, True)
    out.append('<path d="M28 168H866" stroke="#beced2"/>')
    for j, (b, result, details) in enumerate(
        [
            (0, "Same layer", "Eight yes answers meet across the ends. Each run has length 8."),
            (4, "One layer deeper", "Runs of 4 give a question in the next layer."),
            (
                3,
                "No matching layer",
                "The runs have lengths 3, 4, 5 and 4, starting at the last column.",
            ),
        ]
    ):
        y = 187 + 109 * j
        text(28, y + 26, "Start " + str(b), 17, ink, True)
        points = [(t - b) % 16 < 8 for t in r]
        for i, v in enumerate(points):
            out.append(
                f'<rect x="{x(i)}" y="{y}" width="42" height="37" rx="4" fill="{teal if v else pale}"/>'
            )
            text(x(i) + 21, y + 25, "Y" if v else "N", 17, "white" if v else text2, True, True)
        text(28, y + 67, result, 18, teal if j < 2 else "#97401f", True)
        text(28, y + 91, details, 17, text2)
    return "\n".join([*out, "</svg>", ""])


if __name__ == "__main__":
    (ROOT / "layers.svg").write_text(figure())
