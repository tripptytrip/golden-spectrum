"""Exact inference after training, plus audits of the small numerical and finite experiments."""

import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
CODES = range(16)
STATES = (-1, 0, 1)


def check(path):
    for line in (ROOT / path).read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name


def numerator(weights, s, e, scale=1000):
    matrix, bias, out, constant = weights
    inputs = (s, *[1 if e & (1 << j) else -1 for j in range(4)])
    return constant[0] * scale + sum(
        v * max(0, b + sum(x * w for x, w in zip(inputs, vector, strict=True)))
        for vector, b, v in zip(zip(*matrix, strict=True), bias, out, strict=True)
    )


def answer(z):
    return int(z >= 500000) - int(z <= -500000)


def rule(s, e):
    return s if e == 15 else -s if e == 0 else 0


def model():
    check("design.sha256")
    check("frozen.sha256")
    obj = json.loads((DATA / "model.json").read_text())
    assert obj["scale"] == 1000 and obj["parameters"] == 169
    return obj["runs"]


def learned(depth):
    runs = model()[str(depth)]
    w = runs["fits"][runs["selected"]]["weights"]
    return [[answer(numerator(w, s, k)) for k in CODES] for s in STATES]


def transitions():
    rows = []
    results = {}
    for depth, run in model().items():
        assert run["selected"] == min(range(3), key=lambda i: run["fits"][i]["validation"])
        for i, fit in enumerate(run["fits"]):
            ok = 0
            margin = 10**12
            for s in STATES:
                for k in CODES:
                    z = numerator(fit["weights"], s, k)
                    y = answer(z)
                    rows.append([depth, i, int(i == run["selected"]), s, k, z, y, rule(s, k)])
                    ok += int(y == rule(s, k))
                    margin = min(margin, abs(abs(z) - 500000))
            results[depth + "-" + str(i)] = dict(
                selected=i == run["selected"], correct=ok, margin=margin
            )
    with (DATA / "transitions.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            ["training_depth", "fit", "selected", "input", "record", "numerator", "output", "expected"]
        )
        writer.writerows(rows)
    return results


def routes():
    result = defaultdict(
        lambda: defaultdict(
            lambda: dict(rows=0, exact_routes=0, right_final_only=0, wrong=0, wrong_sign_direct_hit=0)
        )
    )
    with (DATA / "routes.csv").open() as f:
        for row in csv.DictReader(f):
            path = list(map(int, row["route"].split()))
            assert path[0] == int(row["t"]) and sum(x - 1 for x in path[:-1]) == int(row["cost"])
            assert all(a > b for a, b in zip(path, path[1:]))
            assert all(v > int(row["hi"]) for v in path[:-1])
            assert (int(row["lo"]) <= path[-1] <= int(row["hi"])) == (row["hit"] != "0")
            good = all(a == 2 * b for a, b in zip(path, path[1:]))
            r = result[row["task"]][row["method"]]
            r["rows"] += 1
            if row["hit"] == row["truth"]:
                assert int(row["hit"]) == path[-1]
                r["exact_routes" if good else "right_final_only"] += 1
            else:
                r["wrong"] += 1
            r["wrong_sign_direct_hit"] += int(row["truth"] == row["direct"] and row["sign"] == "-1")
    return result


def certificate():
    # Records 15, 0 and 1..14 denote full agreement, full disagreement and mixed.
    words = [(0, 0, 0, 15, 0), (15, 0, 15, 0, 15, 0)]
    for c in range(1, 15):
        words.extend([(c, 15, 0), (0, c), (c, c)])
    table = learned(2)
    with (DATA / "certificate.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["word", "learned", "expected"])
        for word in words:
            state = expected = 1
            for v in word:
                state = table[state + 1][v]
                expected = rule(expected, v)
            assert state == expected
            w.writerow([" ".join(map(str, word)), state, expected])
    return len(words)


def main():
    obj = dict(transitions=transitions(), certificates=certificate(), routes=routes())
    print(obj["transitions"], obj["certificates"])
    (DATA / "audit.json").write_text(json.dumps(obj, indent=2) + "\n")


if __name__ == "__main__":
    main()
