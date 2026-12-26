"""Fixed synthetic benchmark. Keep latent state in the sampler and evaluator."""

import argparse
import gzip
import json
import subprocess
import tempfile
from hashlib import sha256
from pathlib import Path

import numpy as np

from model import climb, fit

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
BUDGETS = (240000, 960000, 3840000, 15360000)
PRIMARY = "old"
SERIES = {
    "old": (100, 3, 20),
    "new": (100, 3, 20),
    "low": (100, 1, 10),
    "neutral": (100, 2, 10),
    "n8": (8, 3, 10),
    "n16": (16, 3, 10),
    "n32": (32, 3, 10),
}
HASHES = {
    "credit": "b8e846cee1672dcf1f1f9ffcdd9cddbf0b260c2ba16944279fa1d5d34179131c",
    "replication": "1baee13ba04b2597314ed18e7750a44e5d904d5b9bede2ecbbd8c724bcf82813",
}


def previous():
    rows = {}
    for base, digest in HASHES.items():
        raw = (ROOT.parent / "learn-panels/data" / (base + ".json")).read_bytes()
        assert sha256(raw).hexdigest() == digest
        for r in json.loads(raw):
            if r.get("method", "credit") == "credit" and r["n"] == 100 and r["step"] == 15000:
                rows[r["seed"]] = np.array(r["wiring"]), np.where(np.array(r["logits"]) > 0, 1, -1)
    assert sorted(rows) == list(range(20))
    return rows


def setup(series, seed, old):
    n, q, _ = SERIES[series]
    if series == PRIMARY:
        wiring, z = old[seed]
    else:
        rng = np.random.default_rng([261226960, n, seed])
        wiring = rng.permutation(2 * n)
        z = 2 * rng.integers(2, size=2 * n) - 1
    stream = 261226961000 + 100 * list(SERIES).index(series) + seed
    return wiring, z, stream


def build(exe):
    subprocess.run(
        [
            "g++",
            "-std=c++17",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            str(ROOT / "sample.cpp"),
            "-o",
            str(exe),
        ],
        check=True,
    )


def sample(exe, wiring, q, stream, targets):
    args = [len(wiring) // 2, q, stream, len(targets), *targets, *wiring]
    out = subprocess.run(
        [str(exe)],
        input=" ".join(map(str, args)) + "\n",
        capture_output=True,
        text=True,
        check=True,
    )
    rows = [np.fromstring(line, dtype=np.int64, sep=" ") for line in out.stdout.splitlines()]
    assert [int(line[0]) for line in rows] == list(targets)
    return rows


def state(z, wiring):
    a, b = z[wiring].reshape(2, -1) > 0
    return [int(a.sum()), int(b.sum()), int((a & b).sum()), int((~a & ~b).sum())]


def net(n, q, s):
    # Integer units of 1 / (48 n(n-1)). This is only used in evaluation.
    a, b, r, z = s
    u, v = n - a, n - b
    d = n * (n - 1)
    assert z == n - a - b + r and min(a, b) >= r >= 0
    e = 3 * d - u * (u - 1) - v * (v - 1) - z * (z - 1)
    o = 4 * d - 2 * (u * v + (n - 2) * z)
    return 3 * (q * e + (4 - q) * o) - 16 * (a + b) * (n - 1)


def best(n, q):
    a = n // 2 if q >= 2 else n
    return net(n, q, [a, n - a, 0, 0])


def assess(z, moves, final, wiring, q, values, detail):
    # Only evaluate after the final choice has been made.
    n = len(wiring) // 2
    z = z.copy()
    s = state(z, wiring)
    val = net(n, q, s)
    order = np.argsort(wiring)
    stats = dict(singles=0, pairs=0, partners=0, better=0, tied=0, worse=0)
    trace = []
    for ids, gain in moves:
        z[ids] *= -1
        s = state(z, wiring)
        v = net(n, q, s)
        pair = len(ids) == 2
        same = pair and (order[ids[0]] % n == order[ids[1]] % n)
        stats["pairs" if pair else "singles"] += 1
        stats["partners"] += int(same)
        stats["better" if v > val else "tied" if v == val else "worse"] += 1
        if detail:
            trace.append([ids, float(gain / values[0]), s, v - val])
        val = v
    assert np.array_equal(final, z)
    result = dict(last=s, regret=best(n, q) - val, **stats)
    if detail:
        result["moves"] = trace
    return result


def evaluate(series, seed, wiring, z, values, detail):
    n, q, _ = SERIES[series]
    models, edges, groups, eigen = fit(values)
    # Broken-feedback control. Relabel a trained policy independently of the world.
    if series == "new":
        rng = np.random.default_rng([261226962, n, seed])
        perm = rng.permutation(2 * n)
        a, h = models["pooled"]
        models["shuffled"] = (a[perm], h[np.ix_(perm, perm)])
    models["singles"] = models["pooled"]
    chosen = {method: climb(netw, z, method != "singles") for method, netw in models.items()}
    scores = {
        method: assess(z, moves, last, wiring, q, values, detail and method == "pooled")
        for method, (last, moves) in chosen.items()
    }
    names = groups[wiring]
    distance = int(names[:n].sum() + (~names[n:]).sum())
    truth = edges[wiring[:n], wiring[n:]]
    generic = ~edges & ~np.eye(2 * n, dtype=bool)
    same = groups[:, None] == groups[None, :]
    linear, h = models["pooled"]

    def mean(sub):
        return float(h[sub].mean() / values[0]) if sub.any() else None

    result = dict(
        budget=int(values[0]),
        reads=int(values[1]),
        sole=int(values[2 : 2 + 2 * n].sum()),
        inferred=int(edges.sum() // 2),
        correct=int(truth.sum()),
        errors=min(distance, 2 * n - distance),
        eigen=eigen / values[0],
        coefficients=[
            float(linear[0] / values[0]),
            mean(edges),
            mean(generic & same),
            mean(generic & ~same),
        ],
        scores=scores,
    )
    if detail:
        result["group"] = "".join("1" if x else "0" for x in groups)
        result["edges"] = np.argwhere(np.triu(edges, 1)).tolist()
    return result


def run(series, exe, outdir=DATA):
    n, q, count = SERIES[series]
    targets = BUDGETS if n == 100 else BUDGETS[:-1]
    old = previous() if series == PRIMARY else None
    rows = []
    with (
        (outdir / (series + ".txt.gz")).open("wb") as raw,
        gzip.GzipFile(fileobj=raw, filename="", mode="wb", mtime=0, compresslevel=6) as fp,
    ):
        for seed in range(count):
            wiring, z, stream = setup(series, seed, old)
            records = sample(exe, wiring, q, stream, targets)
            # Keep the final sufficient statistics. Full replay reproduces all snapshots.
            fp.write((" ".join(map(str, records[-1].tolist())) + "\n").encode())
            trials = [
                evaluate(series, seed, wiring, z, v, i == len(records) - 1)
                for i, v in enumerate(records)
            ]
            start = state(z, wiring)
            rows.append(
                dict(
                    seed=seed,
                    stream=stream,
                    wiring=wiring.tolist(),
                    start="".join("1" if x > 0 else "0" for x in z),
                    initial=start,
                    regret=best(n, q) - net(n, q, start),
                    fits=trials,
                )
            )
            print(
                series,
                seed,
                start,
                [(t["correct"], t["errors"], t["scores"]["pooled"]["regret"]) for t in trials],
                flush=True,
            )
    (outdir / (series + ".json")).write_text(
        json.dumps(dict(n=n, quarters=q, rows=rows), separators=(",", ":"), allow_nan=False) + "\n"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("series", nargs="*")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as t:
        exe = Path(t) / "sample"
        build(exe)
        for name in args.series or SERIES:
            run(name, exe)


if __name__ == "__main__":
    main()
