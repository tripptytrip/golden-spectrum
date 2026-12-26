"""Control experiments, including independent small-grid reference algorithms."""

import itertools
import json

import numpy as np

from evaluate import expected, keys, score
from reader import Reader, expand, trained
from repair import exhaustive, one
from train import ROOT, truth


def anonymous(n, rng):
    reference = expected(n)
    shuffle = rng.permutation(n)
    scrambled = [z[:, shuffle].astype(np.uint8) for z in reference]
    x = rng.permutation(scrambled[0]) ^ rng.integers(2, size=(n // 2, 1), dtype=np.uint8)
    return x, [keys(z) for z in scrambled]


def run_gate(read, table, bank, truth):
    n = bank.shape[1]
    raw, level = read(table, bits=bank)
    result = score(expand(raw, n), level, truth)
    return {
        "layers": np.bincount(level).tolist(),
        "total": len(raw),
        "matching": result[3],
        "exact": bool(result[0]),
    }


def projection_sweep(points):
    # A slower, independent enumeration. Between crossings the rank is fixed.
    n = len(points)
    i, j = np.triu_indices(n, 1)
    u = points[i] - points[j]
    transitions = np.sort(np.arctan2(u[:, 0], -u[:, 1]) % np.pi)
    mid = (transitions + np.r_[transitions[1:], transitions[0] + np.pi]) / 2
    value = np.stack([np.cos(mid), np.sin(mid)], axis=1) @ points.T
    return value > np.median(value, axis=1)[:, None]


def naive(table, initial):
    bank = initial.astype(np.uint8)
    response = np.array(table, dtype=np.uint8)
    stages = [keys(bank)]
    while True:
        # No symmetry reduction. Check every old pair again in each generation.
        accepted = {}
        for u, v in itertools.permutations(bank, 2):
            x = response[2 * u + v]
            if x.sum() * 2 == x.size and np.all((x != bank).sum(1) * 2 == x.size):
                accepted[bytes(x ^ x[0])] = x
        if not accepted:
            return stages
        new = np.stack(list(accepted.values()))
        stages.append(keys(new))
        bank = np.vstack([bank, new])


def independent(read, tables, rng):
    clouds = 0
    tests = 0
    for n in (6, 8, 10, 12, 16):
        for _ in range(8):
            points = rng.normal(size=(n, 2))
            direct = projection_sweep(points)
            _, rows = np.unique(direct ^ direct[:, :1], axis=0, return_index=True)
            bank = direct[rows]
            for table in tables:
                raw, stage = read(table, points=points)
                x = expand(raw, n)
                assert [keys(x[stage == s]) for s in np.unique(stage)] == naive(table, bank)
                tests += 1
            clouds += 1
    assert len(read(trained(), points=np.ones((8, 2)))[0]) == 0
    return {"projections": clouds, "with_gates": tests}


def repair_control(n, bank, table, rng):
    # Spot-check the full interface, including identification of the corrupt question.
    for i in range(min(8, len(bank))):
        j = rng.integers(n)
        x = bank.copy()
        x[i, j] ^= 1
        question, suspects = one(x, table)
        assert i == question and j in suspects
    if n == 8:
        # Enumerate all possible repairs, checking the resulting first bank
        # against every cyclic order up to rotation.
        template = expected(n)[0]
        valid = {
            frozenset(keys(template[:, (0, *order)]))
            for order in itertools.permutations(range(1, n))
        }
        for i, j in np.ndindex(bank.shape):
            x = bank.copy()
            x[i, j] ^= 1
            _, suspects = one(x, table)
            matches = []
            for k in range(n):
                x[i, k] ^= 1
                if frozenset(keys(x)) in valid:
                    matches.append(k)
                x[i, k] ^= 1
            assert suspects == matches
    result = exhaustive(bank, table, rng)
    assert result["two"] == 2 * n and result["unique"] == n * (n // 2 - 2)
    return result


def run():
    rng = np.random.default_rng(440971)
    read = Reader().read
    tables = list(itertools.product([0, 1], repeat=4))
    rule = trained()
    reference = independent(read, tables, rng)
    grids = {}
    repairs = {}
    for n in (6, 8, 12, 16, 20, 24, 32, 48, 64, 96, 128, 256, 384, 512, 1024):
        x, goal = anonymous(n, rng)
        grids[n] = run_gate(read, rule, x, goal)
        assert grids[n]["exact"]
        if n % 4 == 0 and n <= 512:
            repairs[n] = repair_control(n, x, rule, rng)
    bank, goal = anonymous(512, rng)
    functions = {t: run_gate(read, t, bank, goal) for t in tables}
    winners = [t for t in tables if functions[t]["exact"]]
    # Enumerate all affine threshold functions by an integer sweep on the square.
    linear = {
        tuple(int(a * u + b * v + c > 0) for u, v in itertools.product((-1, 1), repeat=2))
        for a, b, c in itertools.product(range(-3, 4), repeat=3)
    }
    assert len(linear) == 14 and not linear.intersection(winners) and len(winners) == 2

    def trial(rows, learn):
        return sum(functions[truth(row, learn)]["exact"] for row in rows)

    old = json.loads((ROOT / "data/networks.json").read_text())
    revised = json.loads((ROOT / "data/revised.json").read_text())
    models = {
        name: {
            "before": trial(rows, False),
            "after": trial(rows, True),
            "seeds": len(rows),
            "first": truth(rows[0]),
            "first_result": functions[truth(rows[0])],
        }
        for name, rows in [
            ("original", old),
            ("revised_same", revised[:20]),
            ("revised_new", revised[20:]),
        ]
    }
    damaged = bank.copy()
    damaged[0, 0] ^= 1
    null = np.argsort(rng.random(bank.shape), axis=1) < 256
    assert len(keys(null)) == 256
    fault = {
        name: run_gate(read, rule, data, goal)
        for name, data in [("missing", bank[1:]), ("flip", damaged), ("random", null)]
    }
    t = rng.permutation(512)
    raw, stage = read(rule, points=np.stack([t, t * t], axis=1))
    parabola = score(expand(raw, 512)[:, t.argsort()], stage, [keys(z) for z in expected(512)])
    assert parabola[0]
    return {
        "independent": reference,
        "parabola_hits": parabola[3],
        "grids": grids,
        "training": models,
        "tables": {"".join(map(str, k)): v for k, v in functions.items()},
        "linear": len(linear),
        "damage": fault,
        "repair": repairs,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
