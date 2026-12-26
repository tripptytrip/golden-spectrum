"""A stronger individual-only comparison on the same complementary pilot records."""

import json
from fractions import Fraction

import numpy as np

from half import DATA, FAMILIES, N, batches, proposals
from report import contrast


def exact_heads(row, fit):
    w, b, c, d = fit["weights"]
    h = [
        max(0, Fraction(b0) + sum(v * Fraction(a) for a, v in zip(col, row, strict=True)))
        for col, b0 in zip(zip(*w, strict=True), b, strict=True)
    ]
    return [
        round(
            1000000 * (Fraction(output) + sum(v * Fraction(a) for a, v in zip(col, h, strict=True)))
        )
        for col, output in zip(zip(*c, strict=True), d, strict=True)
    ]


def patterns(obj):
    groups = json.loads((DATA / "model.json").read_text())["runs"]
    nets = [g["fits"][g["selected"]] for g in [groups["joint"], groups["individual"]]]
    leaves = []
    for key, (rows, _) in obj["patterns"].items():
        for row in rows:
            j = exact_heads(row["joint"], nets[0])
            v = exact_heads(row["individual"], nets[1])
            assert j + v == row["scores"][:4]
            if key == "2":
                leaves.append([row["labels"], *j, *v])
    return leaves


def supplemental():
    obj = json.loads((DATA / "types.json").read_text())
    rows = patterns(obj)
    table = np.array([v[1] for v in obj["patterns"].values()])
    saved = json.loads((DATA / "half.json").read_text())
    cases = {}
    for idx, family in enumerate(FAMILIES[:-1]):
        rng = np.random.default_rng([261226801, idx])
        p, last = batches(family, rng)
        L = p[:, :50].sum(axis=1)
        R = p[:, 50:].sum(axis=1)
        active = (L < 2) & (R < 2)
        tied = rng.random(p.shape).argsort(axis=1) / 128
        p, last, tied = p[active], last[active], tied[active]
        signal = p.sum(axis=1) == 1
        chosen = proposals(p, table, tied)[:, :, 0]
        lone = np.argpartition(-p.astype(int) - tied, 50, axis=1)[:, :51]
        # On every single-hit history the network includes the hit and the other half.
        hit = p[signal].argmax(axis=1)
        required = (np.arange(100)[None, :] // 50 != hit[:, None] // 50) | p[signal]
        assert np.all(np.take_along_axis(required, chosen[signal], axis=1))
        assert np.all(np.take_along_axis(p[signal], lone[signal], axis=1).sum(axis=1) == 1)
        j = (np.take_along_axis(last, chosen, axis=1).sum(axis=1) >= 2).astype(int)
        a = (np.take_along_axis(last, lone, axis=1).sum(axis=1) >= 2).astype(int)
        assert N - len(j) + int(j.sum()) == saved[family]["results"]["pair"]["all"]
        assert int(j[signal].sum()) == saved[family]["results"]["pair"]["conditional"]
        cases[family] = dict(
            n=int(signal.sum()),
            joint=int(j[signal].sum()),
            count=int(a[signal].sum()),
            count_all=N - len(a) + int(a.sum()),
            diff=contrast(j[signal].tolist(), a[signal].tolist()),
        )
        print(family, cases[family])
    print(rows)
    (DATA / "controls.json").write_text(json.dumps(dict(cases=cases, scores=rows), indent=2) + "\n")


if __name__ == "__main__":
    supplemental()
