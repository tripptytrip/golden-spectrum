"""Statistical stress test with independently sampled local comparison panels."""

import json
from collections import Counter
from fractions import Fraction
from math import comb, exp, log1p

import numpy as np

from audit import DATA, learned
from graphs import WIDTH, run

DEPTH = 64
ARMS = ((4, 0), (20, 0), (21, 0), (22, 0), (22, 1), (22, 5), (22, 7))


def windows(k):
    q = (k + 1) // 3
    q += 1 - q % 2
    assert k >= 4 and 3 * q + 1 >= k
    return [[0, *[1 + (3 * i + j) % (k - 1) for j in range(3)]] for i in range(q)]


def decode(bits, k, lookup):
    # Mask zero means disagreement and a one means agreement.
    state = np.ones(bits.shape, dtype=np.int8)
    for step in windows(k):
        code = np.zeros_like(state)
        for bit, pos in enumerate(step):
            code |= (((bits >> pos) & 1) << bit).astype("int8")
        state = lookup[state + 1, code]
    return state


def majority_error(r):
    if r == 0:
        return Fraction(0)
    return Fraction(sum(comb(r, i) * 99 ** (r - i) for i in range(r // 2 + 1, r + 1)), 100**r)


def risk(k, r, broken):
    m = DEPTH * WIDTH * (WIDTH - 1) + broken
    links = DEPTH * WIDTH - broken
    p = float(majority_error(r))
    safe = exp(m * log1p(-(2.0 ** (1 - k))) + links * k * log1p(-p))
    old = 1 + sum(p**i + (1 - p) ** i for i in range(1, k))
    expected = (m * (3 - 2.0 ** (2 - k)) + links * old) * max(r, 1)
    return dict(p_error=p, full_probability=safe, budget=(m + links) * k * max(r, 1), expected=expected)


def check_bounds():
    # Verify thresholds without taking powers of tiny probabilities in floating point.
    # Bonferroni: S - S^2 / 2 <= failure <= S. S sums individual failure events.
    for broken in (0, 1):

        def total(k, r):
            return Fraction(8448 + broken, 2 ** (k - 1)) + (768 - broken) * k * majority_error(r)

        for k, r in ((21, 0), (22, 7)):
            assert total(k, r) < Fraction(1, 100)
        for k, r in ((20, 0), (21, 7), (21, 5)):
            p = total(k, r)
            assert p - p * p / 2 > Fraction(1, 100)
        # Even the true probes alone fail too often for five repeats at K >= 21.
        q = (768 - broken) * 21 * majority_error(5)
        assert q - q * q / 2 > Fraction(1, 100)
    assert Fraction(4157056, 2**29) < Fraction(1, 100)
    q = Fraction(4157056, 2**28)
    assert q - q * q / 2 > Fraction(1, 100)


def forward(root, table):
    # Earliest arrival on a strictly layered graph. No later layer can yet contribute.
    y = root
    for step in table.transpose(1, 0, 2, 3):
        y = np.einsum("bij,bi->bj", step, y).clip(-1, 1)
    return y


def used(bits, k):
    # Cost in distinct probes to reach the first conflicting observation, capped at k.
    v = (bits ^ (np.uint32(0) - (bits & 1))) & ((1 << k) - 1)
    low = v & (np.uint32(0) - v)
    return np.where(v == 0, k, np.frexp(low.astype(float))[1])


def main():
    check_bounds()
    learned_table = np.array(learned(2), dtype="int8")
    assert np.array_equal(learned_table[0], -learned_table[2]) and not learned_table[1].any()
    totals = {f"{k}-{r}": {a: Counter() for a in ("intact", "broken")} for k, r in ARMS}
    rng = np.random.default_rng(261226108)
    batch = 32
    for i in range(2048 // batch):
        shape = (batch, DEPTH + 1, WIDTH)
        driver = rng.random(shape).argsort(-1)
        live = driver == 0
        signs = rng.choice(np.array([-1, 1], dtype="int8"), size=shape)
        edges = driver[:, :-1, :, None] == driver[:, 1:, None, :]
        broken = rng.permutation(batch) < batch // 2
        cut = rng.integers(DEPTH, size=batch)
        edges &= ~(
            broken[:, None, None, None]
            & (np.arange(DEPTH) == cut[:, None])[:, :, None, None]
            & live[:, :-1, :, None]
        )
        ground = np.where(edges, signs[:, :-1, :, None] * signs[:, 1:, None, :], 0).astype("int8")
        root = live[:, 0].astype("int8")
        answer = signs[:, -1] * live[:, -1] * np.sum(root * signs[:, 0], 1, keepdims=True)
        answer[broken] = 0
        bits = rng.integers(0, 2**22, ground.shape, dtype=np.uint32)
        positive = ground[edges] > 0
        coin = rng.random((len(positive), 22))
        for k, r in ARMS:
            w = bits.copy()
            if r:
                flags = np.logical_xor(positive[:, None], coin < float(majority_error(r)))
                w[edges] = flags.astype(np.uint32) @ (1 << np.arange(22, dtype=np.uint32))
            else:
                w[edges] = positive.astype(np.uint32) * ((1 << 22) - 1)
            matrix = decode(w, k, learned_table)
            mask = w & ((1 << k) - 1)
            assert np.array_equal(
                matrix, (mask == (1 << k) - 1).astype("int8") - (mask == 0).astype("int8")
            )
            y = forward(root, matrix)
            if i == 0:
                # Check against the full two-way synchronous update. Use 1, a mixed input, for zero.
                code = np.choose(matrix + 1, [0, 1, 15]).astype("int8")
                full, _ = run(learned_table, code[:2], root[:2], DEPTH)
                assert np.array_equal(y[:2], full[:, -1])
            right = (ground == matrix).all(axis=(1, 2, 3))
            ok = (y == answer).all(axis=1)
            assert np.all(ok[right])
            silent = (y == 0).all(axis=1)
            cost = used(w, k).sum(axis=(1, 2, 3)) * max(1, r)
            for label, ix in (("intact", ~broken), ("broken", broken)):
                totals[f"{k}-{r}"][label].update(
                    n=int(ix.sum()),
                    whole=int(right[ix].sum()),
                    correct=int(ok[ix].sum()),
                    silent=int(silent[ix].sum()),
                    cost=int(cost[ix].sum()),
                )
    for k, r in ARMS:
        records = totals[f"{k}-{r}"]
        for b, label in enumerate(("intact", "broken")):
            records[label] = dict(**records[label], **risk(k, r, b))
        print(
            k,
            r,
            [
                (v["whole"], v["correct"], v["silent"], round(v["cost"] / v["n"]))
                for v in records.values()
            ],
            flush=True,
        )
    (DATA / "reliability.json").write_text(json.dumps(totals, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
