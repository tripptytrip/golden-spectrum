"""Standard library recount and optional temporary replay. No project imports."""

import argparse
import csv
import gzip
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from bisect import bisect_right
from itertools import accumulate
from math import comb, gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def document(name):
    return json.loads((DATA / name).read_text())


def tables(name):
    with gzip.open(DATA / name, "rt") if name.endswith(".gz") else (DATA / name).open() as f:
        return list(csv.DictReader(f))


def normalise(v):
    d = gcd(*v)
    return tuple(x // d for x in v)


def minimum(p):
    pref = list(accumulate(sorted(p, reverse=True), initial=0))
    total = pref[-1]
    best = comb(len(p), 2)
    for size, weight in enumerate(pref):
        if size:
            end = max(size, bisect_right(pref, total - weight))
            best = min(best, comb(size, 2) + (end - size) * size)
    return best


def exact():
    cfg = document("model.json")
    model = cfg["model"]
    html = (ROOT / "explore.html").read_text()
    embedded = json.loads(
        html.split('id="learned" type="application/json">')[1].split("</script>")[0]
    )
    assert embedded == model["units"] == [[1, 0, 0, -1, 0], [1, 1, -1, -1, 0]]
    assert model["tied"] == [embedded] and cfg["order"]["selected"] == "CPO"
    lean = (ROOT / "lean/Selector.lean").read_text()
    for name, weights in zip(("first", "second"), embedded, strict=True):
        assert f"def {name} : Unit := ⟨{', '.join(map(str, weights))}⟩" in lean
    train = tables("training.csv.gz")
    pp = set()
    single_errors = 0
    for record in train:
        p = tuple(map(int, record["counts"].split()))
        pp.add(normalise(p))
        c, pairs, o = (
            [v for v, r in zip(p, record["roles"], strict=True) if r == role] for role in "CPO"
        )
        group = 2 * (sum(c) + max(pairs, default=0)) > sum(p)
        good = sum(c) > sum(o) or group
        assert int(good) == int(record["distinguishes"])
        single_errors += group != good
    assert (len(train), single_errors) == (28247, 840)
    small = tables("small.csv")
    new = set()
    for record in small:
        p = tuple(map(int, record["counts"].split()))
        cost = minimum(p)
        assert cost == int(record["optimal"]) == int(record["learned"]) == int(record["first"])
        if normalise(p) not in pp:
            new.add(normalise(p))
            assert cost == int(record["clique"])
    assert len(small) == 784 and len(new) == 734
    large = document("large.json")
    assert len(large) == 242
    for row in large:
        cost, s, u = row["proposed"]
        assert cost == comb(s, 2) + s * u == minimum(row["counts"]) == row["costs"]["first"]
        for tag in ["roles", "random_roles"]:
            roles = row[tag]
            sums = {
                r: sum(x for x, j in zip(row["counts"], roles, strict=True) if j == r)
                for r in "CPO"
            }
            max_p = max(
                (x for x, j in zip(row["counts"], roles, strict=True) if j == "P"), default=0
            )
            good = sums["C"] > sums["O"] or 2 * (sums["C"] + max_p) > sum(row["counts"])
            assert good == (row["forced"] if tag == "random_roles" else True)
    assert large[-1]["proposed"] == [31, 2, 15]
    assert (large[-1]["costs"]["clique"], large[-1]["costs"]["star"]) == (45, 472)
    panels = document("evaluation.json")["panels"]
    assert len(panels) == 15
    assert sum(v["tested"] for v in panels.values()) == 2143502
    for key, val in panels.items():
        d, k = map(int, key.split("-"))
        assert val["q"] == (1 if k > d // 2 else 1 + (d - 2) // (k - 1))
        assert val["tested"] == sum(comb(comb(d, k), i) for i in range(1, val["q"] + 1))
    for i, row in enumerate(tables("widths.csv"), 1):
        assert int(row["width"]) == i
        assert row["minimum_exact_panels"] == (
            "" if i == 1 else "1" if i > 50 else str(1 + 98 // (i - 1))
        )
    print(
        "28,247 labels, 734 new small profiles, 242 large cases and 2,143,502 panel families recounted."
    )


def moving():
    # The 51-link result via direct binomial expansions with scale 3,300.
    d = 3300
    a, b = 1683, 1617
    x, z, w = 833, 2042, 3267
    assert x + z < d and a + b == d
    for m in range(2, 101, 2):
        # Count choices of reversal locations on a given panel, dual to counting panels.
        q = comb(100, m)
        single = 51 * comb(49, m - 1)
        zero = (m - 1) * q + comb(49, m)
        assert d * single <= m * q * x
        assert d * (x * zero + (w - z) * single) <= m * q * x * w
    separate = document("both.json")[1]["rotating"]
    average = document("rotation.json")["results"][1]
    for n, t, mix, weight in [(28, 8, 10, 1), (29, 9, 20, 2)]:
        odd = sum(comb(n, j) * a**j * b ** (n - j) for j in range(t))
        even = max(
            sum(comb(r, j) * x**j * z ** (r - j) for j in range(t, r + 1)) * w ** (n - r)
            for r in range(n + 1)
        )
        if weight == 1:
            assert (odd + even) * 100 < 2 * d**n and average["upper"] == (odd + even) / (2 * d**n)
        else:
            assert 100 * max(odd, even) < d**n
            assert (odd / d**n, even / d**n) == (separate["odd"], separate["even"])
        h = n - 1
        overlap = sum(
            comb(h, j)
            * min(
                (mix * a) ** j * (mix * b) ** (h - j),
                weight * ((mix - 1) * x) ** j * ((mix - 1) * z + w) ** (h - j),
            )
            for j in range(n)
        )
        assert 100 * overlap > (weight + 1) * (mix * d) ** h
    print("Changing 51-link panels. Upper and lower certificates checked at 28 and 29.")


def fixed():
    # Scale 2,500. Directly check the two 51-link thresholds, including
    # the optimal boundary coin and its weighted impossibility certificate.
    d, a, b, x, z = 2500, 1275, 1225, 1225, 1274
    for n in [6877, 6878, 6976, 6977]:
        den = d**n
        odd, even = b**n, z**n
        missed = 0
        wrong = (x + z) ** n
        j = 0
        while odd < even if n <= 6878 else 100 * (missed + odd) <= den:
            missed += odd
            wrong -= even
            odd = odd * (n - j) * a // ((j + 1) * b)
            even = even * (n - j) * x // ((j + 1) * z)
            j += 1
        if n <= 6878:
            assert (100 * (missed + wrong) <= 2 * den) == (n == 6878)
        else:
            assert j == 3461
            assert (100 * (even * missed + odd * wrong) <= (even + odd) * den) == (n == 6977)
            assert 0 <= den - 100 * missed < 100 * odd
    print("Fixed 51-link panels. Exact thresholds checked at 6,878 and 6,977.")


def main():
    if not __debug__:
        raise SystemExit("Enable Python assertions for verification.")
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--lean", action="store_true")
    args = ap.parse_args()
    for name in ["design", "frozen", "followup", "evidence"]:
        for row in (ROOT / (name + ".sha256")).read_text().splitlines():
            digest, rel = row.split()
            assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == digest, rel
    for f in ROOT.glob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", f.read_text()):
            if not link.startswith(("http", "#", "..")):
                assert (ROOT / link.split("#")[0]).exists(), link
    exact()
    moving()
    fixed()
    if args.full:
        with tempfile.TemporaryDirectory(prefix="joint-replay-") as td:
            base = Path(td)
            (base / "data").mkdir()
            for f in ROOT.glob("*.py"):
                shutil.copy2(f, base / f.name)
            for script in ("train", "evaluate", "sampling", "rotate", "both"):
                subprocess.run(
                    [sys.executable, "-B", script + ".py"],
                    cwd=td,
                    check=True,
                    stdout=subprocess.DEVNULL,
                )

            def read(p):
                return gzip.decompress(p.read_bytes()) if p.suffix == ".gz" else p.read_bytes()

            assert {p.name: read(p) for p in DATA.iterdir()} == {
                p.name: read(p) for p in (base / "data").iterdir()
            }
        print("Retraining and independent temporary replay matched all saved results.")
    if args.lean:
        subprocess.run(["bash", "lean/check.sh"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
