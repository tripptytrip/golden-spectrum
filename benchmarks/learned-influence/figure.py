"""Plot the learned one-context responses as vector paths in the paper."""

from fractions import Fraction as F

from game import ROOT
from score import read


def build():
    data = read("bounds")["envelopes"]
    left, bottom, width, height = 35, 19, 351, 108
    pieces = []

    def pt(x, y):
        return f"{left + x * width:.4f} {bottom + y * height:.4f}"

    for y in [0, 0.25, 0.5, 0.75, 1]:
        pieces.append(f"0.82 0.86 0.85 RG .5 w {pt(0, y)} m {pt(1, y)} l S")
    for mode, color in [("two", ".60 .26 .13"), ("one", "0 .41 .38")]:
        vals = [float(F(w)) for w in data[mode]["mean"]["curve"]]
        pieces.append(f"{color} RG {color} rg 1.55 w " + pt(0, vals[0]) + " m")
        for i, v in enumerate(vals[1:], 1):
            pieces.append(pt(i / 12, v) + " l")
        pieces.append("S")
        for i, v in enumerate(vals):
            x = left + i * width / 12
            y = bottom + v * height
            pieces.append(f"{x - 1.8:.3f} {y - 1.8:.3f} 3.6 3.6 re f")
    fig = [
        r"\begingroup\setlength{\unitlength}{1bp}\sffamily\scriptsize\color{slate}",
        r"\begin{picture}(405,134)",
        r"\put(0,0){\pdfliteral{q " + " ".join(pieces) + r" Q}}",
    ]
    for i, txt in enumerate(["0", "0.25", "0.50", "0.75", "1"]):
        fig.append(r"\put(" + str(left + i * width / 4) + r",6){\makebox(0,0){" + txt + "}}")
        fig.append(r"\put(27," + str(bottom + i * height / 4) + r"){\makebox(0,0)[r]{" + txt + "}}")
    fig.append(r"\end{picture}\endgroup")
    return "\n".join(fig) + "\n"


if __name__ == "__main__":
    (ROOT / "chart.tex").write_text(build())
