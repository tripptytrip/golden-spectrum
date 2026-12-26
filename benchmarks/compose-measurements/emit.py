"""Export the selected integer parameters and exact decoder to Lean."""

from audit import ROOT, model


def lean_source():
    run = model()["2"]
    matrix, bias, out, constant = run["fits"][run["selected"]]["weights"]
    rows = [(*v, b, c) for v, b, c in zip(zip(*matrix, strict=True), bias, out, strict=True)]
    units = ",\n  ".join("⟨" + ", ".join(map(str, row)) + "⟩" for row in rows)
    template = (ROOT / "lean/Template.txt").read_text()
    return template.replace("@units@", units).replace("@bias@", str(constant[0] * 1000))


if __name__ == "__main__":
    (ROOT / "lean/Weights.lean").write_text(lean_source())
