"""Follow-up on two disjoint pilot panels. Score all pair types with frozen weights."""

import csv
import gzip
import io
import json
from itertools import combinations_with_replacement, product

import numpy as np

from deploy import DATA, score
from report import FAMILIES, contrast

N = 8192
METHODS = ("pair", "joint", "individual_pair", "individual", "uniform", "frequency", "compatible")


def types(left, right):
    # A class is the half (0 or 1), followed by the reading (0 or 1).
    sets = [(0, 0), (1, 0)]
    if left:
        sets.append((0, 1))
    if right:
        sets.append((1, 1))
    selected = (left, right)
    rows = []
    for (u, h), (v, g) in combinations_with_replacement(sets, 2):
        if h and g and u == v:
            continue
        j = [0] * 8
        ok = True
        weight = 0
        for t in range(2):
            measured = int(t == u) + int(t == v)
            signal = (t == u) * h + (t == v) * g
            key = 3 * selected[t] + measured + 2 * signal
            j[key] += 1
            if selected[t] and key != 6:
                ok = False
            if not selected[t] and measured:
                weight -= 1
        z = [1, min(h, g), 1, max(h, g), 2, left + right]
        a, b = score("joint", [j])[0].tolist()
        c, d = score("individual", [z])[0].tolist()
        vals = [a, b, c, d, 0, h + g, weight if ok else -100]
        rows.append(dict(labels=[2 * u + h, 2 * v + g], joint=j, individual=z, scores=vals))
    best = [[-(10**9)] * len(METHODS) for _ in range(4)]
    for row in rows:
        for label in row["labels"]:
            best[label] = list(map(max, best[label], row["scores"]))
    return rows, best


def batches(kind, rng):
    # Relabel a random split to first half / last half. All true sets are randomly located.
    labels = rng.random((N, 100)).argsort(axis=1)
    a = np.zeros((N, 3), dtype=int)
    b = a + 1
    size = 4 if kind == "four" else 2
    if kind in ("leak", "uniform"):
        mask = rng.random(a.shape) < (0.05 if kind == "leak" else 1.0)
        a = np.where(mask, rng.integers(100, size=a.shape), a)
        other = rng.integers(99, size=a.shape)
        b = np.where(mask, other + (other >= a), b)
    elif kind == "three":
        a = 2 * rng.choice(3, a.shape, p=[0.6, 0.3, 0.1])
        b = a + 1
    elif kind == "hub":
        b = rng.integers(1, 8, size=a.shape)
    elif kind == "matching":
        a = 2 * rng.integers(50, size=a.shape)
        b = a + 1
    else:
        assert kind in ("one", "four")
    loc = np.stack((a, b), axis=-1) if size == 2 else np.broadcast_to(np.arange(4), (N, 3, 4))
    actual = labels[np.arange(N)[:, None, None], loc]
    active = rng.integers(size, size=a.shape) == 0
    bits = np.zeros((N, 3, 100), dtype=bool)
    bits[np.arange(N)[:, None, None], np.arange(3)[None, :, None], actual] = active[:, :, None]
    pilot = np.column_stack([bits[:, 0, :50], bits[:, 1, 50:]])
    return pilot, bits[:, 2, :]


def proposals(pilot, table, ties):
    # The chooser receives only masked readings on the two panels and independent ties.
    left = pilot[:, :50].sum(axis=1)
    right = pilot[:, 50:].sum(axis=1)
    assert max(left.max(), right.max()) <= 1
    status = (np.arange(100) >= 50).astype(int)[None, :] * 2 + pilot
    priority = table[2 * left + right][:, :, :][np.arange(len(left))[:, None], status]
    # All priorities are integers. The same random tie order is used for each method.
    ids = np.argpartition(-priority - ties[:, :, None], 50, axis=1)[:, :51, :]
    return ids


def experiment(kind, rng, table, out):
    pilot, last = batches(kind, rng)
    left, right = pilot[:, :50].sum(axis=1), pilot[:, 50:].sum(axis=1)
    first = left >= 2
    second = (~first) & (right >= 2)
    need = ~(first | second)
    single = (left + right) == 1
    cost = 50 * N + 50 * int((~first).sum()) + 51 * int(need.sum())
    # Random integer tie ranks are independent of label order.
    ties = rng.random(pilot.shape).argsort(axis=1) / 128
    ids = proposals(pilot[need], table, ties[need])
    proof = np.zeros((N, len(METHODS)), dtype=int)
    proof[need] = np.take_along_axis(last[need, :, None], ids, axis=1).sum(axis=1) >= 2
    matched = proof[single]
    for i in range(N):
        out.writerow(
            [
                kind,
                i,
                int(left[i]),
                int(right[i]) if not first[i] else -1,
                *(proof[i].tolist() if need[i] else [-1] * len(METHODS)),
            ]
        )
    results = {}
    for j, name in enumerate(METHODS):
        results[name] = dict(
            conditional=int(matched[:, j].sum()),
            all=int(first.sum() + second.sum() + proof[:, j].sum()),
            paired_diff=contrast(matched[:, j].tolist(), matched[:, 2].tolist()),
        )
    return dict(
        n=N,
        first=int(first.sum()),
        second=int(second.sum()),
        conditional=len(matched),
        cost=cost,
        results=results,
    )


def main():
    scores = {str(2 * a + b): types(a, b) for a, b in product((0, 1), repeat=2)}
    table = np.array([v[1] for v in scores.values()])
    (DATA / "types.json").write_text(
        json.dumps(dict(methods=METHODS, patterns=scores), indent=1) + "\n"
    )
    buffer = io.StringIO()
    w = csv.writer(buffer, lineterminator="\n")
    w.writerow(["family", "id", "first", "second", *METHODS])
    stats = {}
    for i, kind in enumerate(FAMILIES[:-1]):
        r = experiment(kind, np.random.default_rng([261226801, i]), table, w)
        print(
            kind,
            r["first"],
            r["second"],
            r["conditional"],
            r["cost"],
            [(k, a["conditional"], a["all"]) for k, a in r["results"].items()],
            flush=True,
        )
        stats[kind] = r
    (DATA / "half.csv.gz").write_bytes(gzip.compress(buffer.getvalue().encode(), mtime=0))
    (DATA / "half.json").write_text(json.dumps(stats, indent=2) + "\n")


if __name__ == "__main__":
    main()
