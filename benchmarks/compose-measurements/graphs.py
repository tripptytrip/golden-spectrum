"""Anonymous graphs with all cross-layer comparisons. Endpoint truth is used only to score."""

import csv
import gzip
import io
import json

import numpy as np

from audit import CODES, DATA, STATES, learned, rule

DEPTHS = (3, 8, 16, 32, 64)
WIDTH = 12
COUNT = 256


def generate(rng, batch, depth):
    width = WIDTH
    signs = rng.choice(np.array([-1, 1], dtype="int8"), size=(batch, depth + 1, width))
    # Hidden source identities, independently permuted at every layer.
    ids = rng.random(size=signs.shape).argsort(axis=-1)
    valid = ids[:, :-1, :, None] == ids[:, 1:, None, :]
    lost = rng.permutation(batch) < batch // 2
    mark = ids == 0
    cut = rng.integers(depth, size=batch)
    valid &= ~(
        lost[:, None, None, None]
        & (np.arange(depth) == cut[:, None])[:, :, None, None]
        & mark[:, :-1, :, None]
    )
    s = signs[:, :-1, :, None] * signs[:, 1:, None, :]
    code = np.where(s == 1, 15, 0)
    # Every unrelated pair gets its own panel of historical contrasts.
    clean = np.where(valid, code, rng.integers(1, 15, size=code.shape)).astype("int8")
    raw = np.where(valid, code, rng.integers(0, 16, size=code.shape)).astype("int8")
    levels = clean.reshape(batch, depth, -1)
    shuffled = np.take_along_axis(
        levels, rng.random(size=levels.shape).argsort(axis=2), axis=2
    ).reshape(clean.shape)
    root = mark[:, 0].astype("int8")
    target = np.sum(root * signs[:, 0], axis=1, keepdims=True)
    truth = signs * mark * target[:, None, :]
    truth[lost[:, None] & (np.arange(depth + 1) > cut[:, None])] = 0
    extra = (~valid) & ((raw == 0) | (raw == 15))
    return (
        root,
        truth.astype("int8"),
        clean,
        shuffled,
        raw,
        extra.sum(axis=(1, 2, 3)),
        (~valid).sum(axis=(1, 2, 3)),
    )


def run(table, edges, root, steps):
    # Generic three-state message passing, including for the one-step ablation.
    # Each undirected edge is used in both directions from the previous synchronous state.
    lookup = np.asarray(table, dtype="int8").reshape(-1)
    states = np.zeros((len(root), edges.shape[1] + 1, root.shape[-1]), dtype="int8")
    states[:, 0] = root
    for _ in range(steps):
        old = states
        origin = (old + 1) * 16
        states = old.copy()
        states[:, 1:] += np.take(lookup, edges + origin[:, :-1, :, None], mode="clip").sum(
            axis=2, dtype="int8"
        )
        states[:, :-1] += np.take(lookup, edges + origin[:, 1:, None, :], mode="clip").sum(
            axis=3, dtype="int8"
        )
        np.clip(states, -1, 1, out=states)
    return states, old


def chain():
    rng = np.random.default_rng(261226107)
    tbl = learned(2)
    ans = []
    for length in (3, 11, 100, 1024, 1000000):
        seq = (rng.integers(0, 2, length, dtype="int8") * 15).tolist()
        value = 1
        for e in seq:
            value = tbl[value + 1][e]
        truth = (-1) ** seq.count(0)
        assert value == truth
        seq[length // 2] = 7
        broken = 1
        for e in seq:
            broken = tbl[broken + 1][e]
        assert broken == 0
        ans.append([length, truth, value, broken])
    return ans


def pack(array):
    return "".join("0+-"[int(a)] for a in array)


def main():
    direct = learned(1)
    selected = learned(2)
    logical = [[rule(s, k) for k in CODES] for s in STATES]
    rows = []
    summary = {}
    for depth in DEPTHS:
        rng = np.random.default_rng([261226106, depth])
        root, truth, clean, mixed, raw, extra, free = generate(rng, COUNT, depth)
        later, final = run(selected, clean, root, depth + 1)
        assert np.array_equal(later, final)
        exact = run(logical, clean, root, depth)[0]
        assert np.array_equal(exact, truth)
        policies = dict(
            trained=final,
            symbolic=exact,
            one_round=run(selected, clean, root, 1)[0],
            short_training=run(direct, clean, root, depth)[0],
            shuffled=run(selected, mixed, root, depth)[0],
            unfiltered=run(selected, raw, root, depth)[0],
        )
        end = truth[:, -1]
        live = (end != 0).any(axis=1)
        group = {}
        assert live.sum() == COUNT // 2
        for key, messages in policies.items():
            y = messages[:, -1]
            correct = (y == end).all(axis=1)
            zero = (y == 0).all(axis=1)
            group[key] = dict(
                connected=int(correct[live].sum()),
                broken=int(correct[~live].sum()),
                silent_connected=int(zero[live].sum()),
                all_vertices=int((messages == truth).all(axis=(1, 2)).sum()),
            )
        summary[str(depth)] = group
        for i in range(COUNT):
            rows.append(
                [
                    depth,
                    i,
                    pack(end[i]),
                    int(extra[i]),
                    int(free[i]),
                    *[pack(y[i, -1]) for y in policies.values()],
                ]
            )
        print(depth, [(k, s["connected"], s["broken"]) for k, s in group.items()], flush=True)
    stream = io.StringIO()
    out = csv.writer(stream, lineterminator="\n")
    out.writerow(["depth", "id", "truth", "spurious", "unrelated", *policies])
    out.writerows(rows)
    (DATA / "graphs.csv.gz").write_bytes(gzip.compress(stream.getvalue().encode(), mtime=0))
    obj = dict(
        results=summary,
        spurious=sum(row[3] for row in rows),
        unrelated=sum(row[4] for row in rows),
        chains=chain(),
    )
    print(obj["spurious"], obj["unrelated"], obj["chains"])
    (DATA / "graphs.json").write_text(json.dumps(obj, indent=2) + "\n")


if __name__ == "__main__":
    main()
