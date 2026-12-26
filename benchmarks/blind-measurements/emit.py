"""Export the exact binary floating-point parameters as scaled integers for Lean."""

import json
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def source():
    fit = json.loads((ROOT / "data/model.json").read_text())["runs"]["joint"]
    a, b, c, d = fit["fits"][fit["selected"]]["weights"]
    values = b + d + sum(a, []) + sum(c, [])
    assert len(values) == 266
    scale = max(Fraction(v).denominator for v in values)

    def scaled(v):
        r = scale * Fraction(v)
        assert r.denominator == 1
        return r.numerator

    lines = []
    for v, bias, (p, q) in zip(zip(*a, strict=True), b, c, strict=True):
        lines.append(f"  ⟨{[scaled(x) for x in v]}, {scaled(bias)}, {scaled(p)}, {scaled(q)}⟩")
    template = (ROOT / "lean/Template.txt").read_text()
    return (
        template.replace("@SCALE@", str(scale))
        .replace("@ROWS@", ",\n".join(lines))
        .replace("@PAIR@", str(scaled(d[0])))
        .replace("@PANEL@", str(scaled(d[1])))
    )


if __name__ == "__main__":
    (ROOT / "lean/Model.lean").write_text(source())
