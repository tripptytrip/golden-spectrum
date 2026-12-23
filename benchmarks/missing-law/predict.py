"""Record alarms and forecasts before comparing against the unseen size."""

import csv
import hashlib

import numpy as np

from design import DATA, LOOKS, NOISE, ROOT, SPLIT, groups, moments
from detector import NAMES, comparison, read_model


def check_freeze():
    for line in (ROOT / "frozen.sha256").read_text().splitlines():
        sha, name = line.split()
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == sha, name


def compute(split):
    w, thresholds = read_model(DATA / "model.json")
    count = 0
    for k, j, beta, logs in groups(split):
        n = NOISE[j][0]
        outputs = []
        for m in LOOKS:
            y, var = moments(logs[:, :m])
            scores, b, old, new = comparison(k, n, y, var, w)
            bits = scores > thresholds[f"{k}-{j}"]
            outputs.append(np.column_stack([bits, b, old, new]))
        mat = np.column_stack(outputs)
        assert np.isfinite(mat).all()
        for row in mat:
            yield [
                split,
                count,
                k,
                n,
                beta,
                *[int(v) if i % 6 < 3 else float(v) for i, v in enumerate(row)],
            ]
            count += 1


def record():
    check_freeze()
    columns = [f"{s}_{stage}" for stage in (2, 3) for s in (*NAMES, "shape", "old", "new")]
    dest = DATA / "forecasts.csv"
    with dest.open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["split", "id", "pair", "n", "beta", *columns])
        for split in SPLIT[3:]:
            writer.writerows(compute(split))
    sha = hashlib.sha256(dest.read_bytes()).hexdigest()
    (DATA / "forecasts.sha256").write_text(f"{sha}  data/forecasts.csv\n")
    print(sha)


if __name__ == "__main__":
    record()
