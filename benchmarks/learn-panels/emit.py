"""Move every stored pilot and reader coefficient into exact integer arithmetic."""

from theory import ROOT, read, scaled


def literal(r):
    return "⟨" + ", ".join(map(str, r)) + "⟩"


def structure(items, tail):
    return literal(["[\n    " + ",\n    ".join(literal(r) for r in items) + "\n  ]", *tail])


def source():
    body = []
    all_names = []
    directions = []
    for name, g in read("pilots")["runs"].items():
        for f in g["fits"]:
            k = f["seed"]
            s, units, bias = scaled(f)
            label = name + str(k)
            net = structure([w + [b] + v for w, b, v in units], [x * s for x in bias])
            body.append(f"def {label} : Net := {net}\n")
            all_names.append(label)
            if g["symmetric"]:
                balance = name == "three_quarters" or (name == "half" and k == 2)
                directions.append("(" + label + ", " + str(balance).lower() + ")")
    for f in read("reader")["fits"]:
        s, units, bias = scaled(f)
        net = structure([w + [b] + v for w, b, v in units], [bias[0] * s])
        body.append(f"def reader{f['seed']} : Reader := {net}\n")
    return (
        (ROOT / "lean/Template.txt")
        .read_text()
        .replace("@DECLS@", "\n".join(body))
        .replace("@ALL@", ", ".join(all_names))
        .replace("@DIRECTIONS@", ",\n  ".join(directions))
    )


if __name__ == "__main__":
    (ROOT / "lean/Model.lean").write_text(source())
