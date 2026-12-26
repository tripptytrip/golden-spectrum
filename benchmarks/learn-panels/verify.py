"""Standalone arithmetic, ledger and integrity checks. Optional full training replay and Lean."""

import argparse
import csv
import gzip
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from itertools import combinations, product
from pathlib import Path

from emit import source
from theory import DATA, ROOT, SIZES, F, certificate, optimum, read, score
from viewer import source as viewer_source


def integrity():
    for path in sorted(ROOT.glob("*.sha256")):
        for line in path.read_text().splitlines():
            sha, name = line.split("  ", 1)
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == sha, name
    assert source() == (ROOT / "lean/Model.lean").read_text()
    assert viewer_source() == (ROOT / "explore.html").read_text()


def check_models():
    c = certificate()
    assert c == read("certificate")
    print(
        "Recomputed integer bounds, reader signs, all scrambled masks and",
        sum(r["masks"] for r in c["audit"]),
        "unrestricted two-panel designs.",
    )
    pilots = read("pilots")["runs"]
    for g in [*pilots.values(), read("reader")]:
        assert g["selected"] == max(range(3), key=lambda i: g["fits"][i]["reward"])
        for f in g["fits"]:
            best = max((r[1], r[0]) for r in f["curve"] if r[0])
            assert best == (f["reward"], f["step"])
    for name, g in read("transfer").items():
        p = F(pilots[name]["rate"])
        for f, proof in zip(g["fits"], c["bounds"][name], strict=True):
            assert F(proof["skip"]) > 0 and F(proof["repeat"]) > 0
            for n, r in zip(SIZES, f["greedy"], strict=True):
                assert r["n"] == n and r["repeated"] == r["omitted"] == 0
                a, b = r["first"], r["second"]
                hit, net = score(n, a, b, 0, p)
                assert a + b == n and (hit, net, optimum(n, p)[1] - net) == tuple(
                    F(r[k]) for k in ("hit", "net", "regret")
                )
                if name != "untied":
                    assert r["regret"] == "0"
                    assert (abs(a - b) <= 1) == (proof["choice"] == "balance")
                if p == F(3, 4):
                    assert (optimum(n, p)[1] - net) * 48 * n * (n - 1) == 3 * ((a - b) ** 2 - n % 2)
    for f in c["readers"]:
        for k, v in f["logits"].items():
            assert (F(v) > 0) == [False, True, 5 not in divmod(int(k), 8)][f["seed"]]
    for key in ("", "_fresh"):
        for name in ("credit", "matched"):
            rr = [r for r in c["flat"] if r["method"] == name + key and r["steps"] == 15000]
            assert len(rr) == 10 and sum(r["complement"] for r in rr) == (
                10 if name == "credit" else 0
            )
    assert (
        sum(
            r["optimal"]
            for r in c["flat"]
            if r["steps"] == 15000 and r["method"].startswith("credit")
        )
        == 3
    )
    print(
        "Verified validation choices, greedy transfer scores and both sets of ten scrambled runs."
    )


def conditional():
    # An independent posterior check. Accumulate integer masses on all no-double observations.
    count = 0
    for n in (4, 6, 8, 10):
        a = (1 << (n // 2)) - 1
        b = ((1 << n) - 1) ^ a
        posterior = {}
        for i, j in combinations([1 << k for k in range(n)], 2):
            pair = i | j
            for even, options, weight in ((True, (0, pair), 3), (False, (i, j), 1)):
                for x, y in product(options, repeat=2):
                    u, v = x & a, y & b
                    if max(u.bit_count(), v.bit_count()) > 1:
                        continue
                    hist = posterior.setdefault((u, v), [0, {}])
                    hist[0] += weight
                    if even:
                        hist[1][pair] = hist[1].get(pair, 0) + weight
        for (u, v), (total, mass) in posterior.items():
            keep = (u or a) | (v or b)
            # Multiply expected third reward by 6*n*total.
            values = [
                3 * n * sum(w for pair, w in mass.items() if pair & mask == pair)
                - 2 * total * mask.bit_count()
                for mask in range(1 << n)
            ]
            assert values[keep] == max(values) and values.count(values[keep]) == 1
            count += 1
    print(
        "Exhausted all third masks for",
        count,
        "unresolved complementary histories at sizes 4, 6, 8, 10.",
    )


def ledger():
    ref = read("results")
    cols = (
        "first_hit",
        "early",
        "witness",
        "one_hit",
        "from_one",
        "pilot_reads",
        "third_reads",
        "reads",
    )
    keys = ("hit", "witness", "reads")
    totals = {
        m: dict(
            **dict.fromkeys(cols, 0),
            learned_minus_method={k: dict(plus=0, minus=0, total=0, squares=0) for k in keys},
        )
        for m in ref["methods"]
    }
    even = 0
    with gzip.open(DATA / "trials.csv.gz", "rt") as src:
        rd = csv.reader(src)
        assert next(rd) == ["even"] + [
            m + "_" + k for m in totals for k in ("first", "second", "cost", "third", "witness")
        ]
        for t, record in enumerate(rd, 1):
            r = list(map(int, record))
            even += r[0]
            assert len(r) == 1 + 5 * len(totals)
            primary = (int(r[1] + r[2] > 0), r[5], r[3] + r[4])
            for i, (m, result) in enumerate(totals.items()):
                x, y, c, d, w = r[5 * i + 1 : 5 * i + 6]
                hit = int(x + y > 0)
                early = int(max(x, y) == 2)
                single = int(x + y == 1)
                assert early <= w <= r[0] and d <= 100 and (not early or d == 0)
                if m != "independent":
                    assert c == 100
                if m in ("learned", "prescribed"):
                    assert d == (0 if early else [100, 51, 2][x + y])
                if m == "full":
                    assert d == (0 if early else 100) and w == primary[1]
                if m in ("previous51", "random51"):
                    assert d == (0 if early else 51)
                if m == "previous51" and single:
                    assert w == primary[1]
                val = (hit, w, c + d)
                for name, z in zip(
                    cols, (hit, early, w, single, w * single, c, d, c + d), strict=True
                ):
                    result[name] += z
                for name, u, v in zip(keys, primary, val, strict=True):
                    out = result["learned_minus_method"][name]
                    out["plus"] += int(u > v)
                    out["minus"] += int(u < v)
                    out["total"] += u - v
                    out["squares"] += (u - v) ** 2
    assert (t, even, totals) == (ref["trials"], ref["even"], ref["methods"])
    print("Recounted all", t, "matched cases, seven policies, costs and paired differences.")


def replay():
    env = dict(
        os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1"
    )
    with tempfile.TemporaryDirectory() as temp:
        base = Path(temp) / "learn-panels"
        (base / "data").mkdir(parents=True)
        for p in ROOT.glob("*.py"):
            shutil.copy(p, base)
        old = Path(temp) / "blind-measurements/data"
        old.mkdir(parents=True)
        shutil.copy(ROOT.parent / "blind-measurements/data/types.json", old)
        for script in (
            "train",
            "reader",
            "scramble",
            "credit",
            "matched",
            "replicate",
            "theory",
            "transfer",
            "witnesses",
        ):
            print("Replaying", script, flush=True)
            subprocess.run(
                [sys.executable, script + ".py"],
                cwd=base,
                env=env,
                check=True,
                stdout=subprocess.DEVNULL,
            )
        for p in DATA.iterdir():
            if p.is_file():
                q = base / "data" / p.name
                get = (
                    (lambda x: gzip.decompress(x.read_bytes()))
                    if p.suffix == ".gz"
                    else (lambda x: x.read_bytes())
                )
                assert get(q) == get(p), p.name
        print("Reproduced the saved weights, decisions, summaries and uncompressed ledger exactly.")


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--lean", action="store_true")
    args.add_argument("--full", action="store_true")
    flags = args.parse_args()
    if not __debug__:
        raise RuntimeError("Checks require Python assertions.")
    integrity()
    check_models()
    conditional()
    ledger()
    if flags.lean:
        subprocess.run(["bash", str(ROOT / "lean/check.sh")], check=True)
    if flags.full:
        replay()
    print("Checks passed.")


if __name__ == "__main__":
    main()
