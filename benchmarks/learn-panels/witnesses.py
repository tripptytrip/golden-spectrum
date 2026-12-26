"""Matched prospective specimens. No decision receives the hidden pair or future bits."""

import csv
import gzip
import io
import json
from hashlib import sha256

import numpy as np

from reader import logits
from theory import DATA, ROOT, read, write
from transfer import draws, weights

METHODS = ("learned", "prescribed", "independent", "random51", "previous51", "full", "one_full")
N = 65536
SIZE = 100
BLOCK = 2048
TYPE_SHA = "af10bf835fc57653514238778dfe065bc08ed5926bfe3a5e56e61f95f5d9e35f"


def previous():
    types = (ROOT.parent / "blind-measurements/data/types.json").read_bytes()
    assert sha256(types).hexdigest() == TYPE_SHA
    source = json.loads(types)
    assert source["methods"][0] == "pair"
    return np.array([[t[0] for t in source["patterns"][str(k)][1]] for k in range(4)])


def response(mask, seen, method, table, ties, old):
    left = (seen & 1).sum(axis=1)
    right = (seen >> 1).sum(axis=1)
    assert max(left.max(), right.max()) <= 1
    if method in ("full", "random51", "previous51"):
        if method == "full":
            return np.ones_like(mask, dtype=bool)
        priority = ties
        if method == "previous51":
            assert ((mask == 1) | (mask == 2)).all() and ((mask == 1).sum(axis=1) == 50).all()
            kind = 2 * (mask == 2) + (seen > 0)
            priority = old[(2 * left + right)[:, None], kind] + ties
        indices = np.argpartition(-priority, 50, axis=1)[:, :51]
        answer = np.zeros_like(mask, dtype=bool)
        np.put_along_axis(answer, indices, True, axis=1)
        return answer
    key = (
        (mask & 1)
        + 2 * (seen & 1)
        + 4 * left[:, None]
        + 8 * (mask >> 1)
        + 16 * (seen >> 1)
        + 32 * right[:, None]
    )
    return table[key] > 0


def assess(m, mask, bits, last, table, ties, old):
    visible = mask & bits
    left = (visible & 1).sum(1)
    right = (visible >> 1).sum(1)
    early = (left == 2) | (right == 2)
    cost = (mask & 1).sum(1) + (mask >> 1).sum(1)
    answer = np.zeros_like(mask, dtype=bool)
    go = ~early
    answer[go] = response(mask[go], visible[go], m, table, ties[go], old)
    if m in ("prescribed", "learned"):
        # Cross-check only. No reference design in response().
        single = go & (left + right == 1)
        opposite = np.where(left[:, None] == 1, mask == 2, mask == 1)
        assert np.array_equal(answer[single], ((visible != 0) | opposite)[single])
        assert (answer[go & (left + right == 0)]).all()
        assert np.array_equal(
            answer[go & (left + right == 2)], (visible > 0)[go & (left + right == 2)]
        )
    double = early | ((last & answer).sum(1) == 2)
    return np.column_stack((left, right, cost, answer.sum(1), double))


def contrast(x, y):
    d = x - y
    return dict(
        plus=int((d > 0).sum()), minus=int((d < 0).sum()), total=int(d.sum()), squares=int(d @ d)
    )


def summarize(data):
    even = data[:, 0]
    groups = data[:, 1:].reshape(len(data), len(METHODS), 5)
    info = {}
    for k, m in enumerate(METHODS):
        a, b, c, d, w = groups[:, k].T
        hit = ((a + b) > 0).astype(int)
        early = (a == 2) | (b == 2)
        assert (w <= even).all() and (w[early] == 1).all() and (d[early] == 0).all()
        cost = c + d
        record = dict(
            first_hit=int(hit.sum()),
            early=int(early.sum()),
            witness=int(w.sum()),
            one_hit=int((a + b == 1).sum()),
            from_one=int(w[a + b == 1].sum()),
            pilot_reads=int(c.sum()),
            third_reads=int(d.sum()),
            reads=int(cost.sum()),
        )
        if k == 0:
            primary = (hit, w, cost)
        record["learned_minus_method"] = {
            name: contrast(u, v)
            for name, u, v in zip(("hit", "witness", "reads"), primary, (hit, w, cost), strict=True)
        }
        info[m] = record
    return dict(trials=len(data), even=int(even.sum()), methods=info)


def main():
    rng = np.random.default_rng(261226936)
    group = read("pilots")["runs"]["three_quarters"]
    f = group["fits"][group["selected"]]
    g = read("reader")
    table = logits(weights(g["fits"][g["selected"]]))[1]
    old = previous()
    chunks = []
    for _ in range(N // BLOCK):
        # Construct a complete set of potential outcomes before making any decisions.
        ij = rng.random((BLOCK, SIZE)).argsort(axis=1)[:, :2]
        even = rng.random(BLOCK) < 0.75
        coin = rng.integers(0, 2, (BLOCK, 3), dtype=np.int8)
        flips = np.zeros((BLOCK, SIZE, 3), dtype=np.int8)
        rows = np.arange(BLOCK)
        flips[rows, ij[:, 0]] = coin
        flips[rows, ij[:, 1]] = np.where(even[:, None], coin, 1 - coin)
        bits = flips[:, :, 0] + 2 * flips[:, :, 1]
        last = flips[:, :, 2].astype(bool)
        # Index positions by their visit order. The hidden pair is uniform in this order.
        learned = draws(group, f, SIZE, rng, BLOCK, True)
        assert ((learned == 1).sum(1) == 50).all() and ((learned == 2).sum(1) == 50).all()
        fixed = np.broadcast_to(np.where(np.arange(SIZE) < 50, 1, 2), learned.shape)
        masks = {
            "prescribed": fixed,
            "independent": rng.integers(0, 4, learned.shape, dtype=np.int8),
            "one_full": np.ones_like(learned),
        }
        ties = rng.random(learned.shape).argsort(axis=1) / 128.0
        chunks.append(
            np.column_stack(
                [even]
                + [assess(m, masks.get(m, learned), bits, last, table, ties, old) for m in METHODS]
            )
        )
    data = np.vstack(chunks)
    with io.StringIO() as buffer:
        w = csv.writer(buffer, lineterminator="\n")
        w.writerow(
            ["even"]
            + [f"{m}_{k}" for m in METHODS for k in ("first", "second", "cost", "third", "witness")]
        )
        w.writerows(data.tolist())
        with (
            (DATA / "trials.csv.gz").open("wb") as raw,
            gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as out,
        ):
            out.write(buffer.getvalue().encode())
    info = summarize(data)
    write("results", info)
    print("trials", info["trials"], "even", info["even"])
    for k, v in info["methods"].items():
        print(k, {u: y for u, y in v.items() if u != "learned_minus_method"}, v["reads"] / N)


if __name__ == "__main__":
    main()
