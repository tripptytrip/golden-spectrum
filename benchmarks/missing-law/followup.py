"""New draws for combining two signals at a shared false alarm budget."""

import csv
import hashlib
import json

import numpy as np

from design import DATA, LOOKS, NOISE, PAIRS, ROOT, SIZES, moments, shape
from detector import comparison, fit, read_model
from predict import check_freeze
from score import paired

SETS = ("calibration", "present", "missing", "novel", "bend")
COMBINE = {"hybrid": (0, 1), "direct": (2, 1)}
SINGLE = ("network", "gain", "third")
METHODS = (*SINGLE, *COMBINE)
LEVELS = (1980, 1990)
NEW = (0.25, 0.75, 1.25, 1.75, 2.25, 2.75)


def blocks(name):
    for k, (a, b) in enumerate(PAIRS):
        for j, (n, sd) in enumerate(NOISE):
            specs = {
                "calibration": ((a, b), 1999),
                "present": ((a, b), 400),
                "missing": ((3 - a - b,), 400),
                "novel": (NEW, 100),
                "bend": ((-99,), 120),
            }
            truths, size = specs[name]
            for t, beta in enumerate(truths):
                rng = np.random.default_rng([231226829, SETS.index(name), k, j, t])
                l0 = rng.uniform(np.log(10), np.log(100), (size, 1))
                h = np.exp(rng.uniform(np.log(0.15), np.log(1.45), (size, 1)))
                u = (
                    np.where(SIZES <= 32, (SIZES - 8) / 24, 1 + 0.2 * np.log(SIZES / 32))
                    if name == "bend"
                    else shape(SIZES, beta)
                )
                logs = (l0 + h * u)[:, :, None] + rng.normal(0, sd, (size, len(SIZES), n))
                yield k, j, beta, logs


def outputs(k, j, observed, w):
    # Keep only the ten settings available for diagnosis.
    assert observed.shape[1] == 10
    y, var = moments(observed)
    scores = []
    predictions = []
    for m in LOOKS:
        yc, vc = y[:, :m], var[:, :m]
        raw, beta, old, new = comparison(k, NOISE[j][0], yc, vc, w)
        third = 3 - sum(PAIRS[k])
        r = fit(yc, third)[0]
        best = raw[:, 1] * (m - 2)
        direct = best - (r * r).sum(1) / vc.mean(1)
        scores.append(np.column_stack([raw[:, 0], raw[:, 2], direct]))
        predictions.append(np.column_stack([old, new]))
    return np.stack(scores), np.column_stack(predictions)


def calibrate(w):
    cut = {}
    stats = {}
    for k, j, beta, logs in blocks("calibration"):
        scores, _ = outputs(k, j, logs[:, :10], w)
        maxima = scores.max(0)
        assert len(maxima) == 1999 and beta in PAIRS[k]
        bounds = np.sort(maxima, axis=0)[np.array(LEVELS) - 1]
        stats[f"{k}-{j}-{beta}"] = bounds.tolist()
        key = f"{k}-{j}"
        cut[key] = np.maximum(cut.get(key, -np.inf), bounds)
    return cut, stats


def observations(name, w, cut):
    idx = 0
    for k, j, beta, logs in blocks(name):
        scores, forecasts = outputs(k, j, logs[:, :10], w)
        full, half = cut[f"{k}-{j}"]
        pair = scores > half
        flags = [
            *(scores > full).transpose(2, 0, 1),
            *(pair[:, :, a] | pair[:, :, b] for a, b in COMBINE.values()),
            *pair.transpose(2, 0, 1),
        ]
        packed = np.stack(flags)
        # Neither the alarms nor their forecasts can access this fresh value.
        check = logs[:, 10, :].mean(1)
        for i in range(len(logs)):
            tags = ["".join(map(str, values.astype(int))) for values in packed[:, :, i]]
            yield [name, idx, k, NOISE[j][0], beta, *tags, *forecasts[i], check[i]]
            idx += 1


def report(rows):
    stats = {}
    flags = {}
    for method in METHODS:
        selected = []
        flags[method] = [int("1" in r[method]) for r in rows]
        for r in rows:
            if r[method] == "00":
                continue
            stage = str(2 + r[method].index("1"))
            value = float(r["check_log"])
            selected.append([abs(float(r[field + stage]) - value) for field in ("old", "new")])
        x = np.asarray(selected).reshape(-1, 2)
        stats[method] = dict(
            either=sum(flags[method]),
            first=sum(r[method][0] == "1" for r in rows),
            improved=int((x[:, 0] > x[:, 1]).sum()),
            tied=int((x[:, 0] == x[:, 1]).sum()),
            worsened=int((x[:, 0] < x[:, 1]).sum()),
        )
    contrasts = {}
    for name in ("network", "gain", "direct", "third"):
        diff = [a - b for a, b in zip(flags["hybrid"], flags[name], strict=True)]
        contrast = paired(rows, diff)
        contrast["hybrid_only"] = contrast.pop("network_only")
        contrasts[name] = contrast
    tables = {}
    for field in ("n", "pair", "beta"):
        tables[field] = {}
        for v in sorted({row[field] for row in rows}):
            members = [i for i, r in enumerate(rows) if r[field] == v]
            tables[field][v] = dict(
                size=len(members), **{m: sum(flags[m][i] for i in members) for m in METHODS}
            )
    return dict(n=len(rows), stats=stats, hybrid_minus=contrasts, breakdown=tables)


def main():
    check_freeze()
    for line in (ROOT / "followup.sha256").read_text().splitlines():
        sha, path = line.split()
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == sha
    w, _ = read_model(DATA / "model.json")
    cuts, records = calibrate(w)
    output = {"cutoffs": {k: v.tolist() for k, v in cuts.items()}, "by_truth": records, "results": {}}
    path = DATA / "additional.csv"
    with path.open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "split",
                "id",
                "pair",
                "n",
                "beta",
                *METHODS,
                *[s + "_half" for s in SINGLE],
                "old2",
                "new2",
                "old3",
                "new3",
                "check_log",
            ]
        )
        for name in SETS[1:]:
            writer.writerows(observations(name, w, cuts))
    with path.open() as f:
        rows = list(csv.DictReader(f))
    for name in SETS[1:]:
        r = report([row for row in rows if row["split"] == name])
        output["results"][name] = r
        print(name, r["n"], {m: v["either"] for m, v in r["stats"].items()})
    (DATA / "additional.json").write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
