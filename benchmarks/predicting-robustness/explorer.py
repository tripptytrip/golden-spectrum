"""Make an offline viewer from just the two final panels."""

import argparse
import json

from report import DATA, table


def rows():
    for name in ("check", "challenge"):
        p, a, l, g, w = [
            table(name, key) for key in ("halves", "reference", "lower", "guard", "witness")
        ]
        for j, x in enumerate(p["ten"]):
            keep = bool(x > 0 and g["gap16"][j] >= x / 1.01)
            actual = a["chosen"][j]
            yield [
                int(p["centre"][j]),
                p["radius"][j],
                int(p["periods"][j]),
                int(p["ten_phase"][j]),
                x,
                l["lower"][j],
                l["direct"][j],
                actual,
                keep,
                int(g["count16"][j]),
                int(a["code"][j]),
                bool(a["eligible"][j]),
                int(w["point"][j]),
                int(w["opposite"][j]),
                int(w["other"][j]),
                bool(keep and abs(x - actual) > 0.01 * actual),
            ]


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    data = list(rows())
    assert (
        len(data) == 3072
        and sum(row[-1] for row in data) == 9
        and sum(row[11] for row in data) == 571
    )
    folder = DATA.parent
    doc = (
        (folder / "viewer.html.in")
        .read_text()
        .replace("/*RESULTS*/", json.dumps(data, separators=(",", ":"), allow_nan=False))
    )
    target = folder / "explore.html"
    if args.write:
        target.write_text(doc)
    else:
        assert target.read_text() == doc
    print("Verified", len(data), "views")
