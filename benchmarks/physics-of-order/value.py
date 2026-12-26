"""Choose a split using calibration outcomes only. Keep the withheld outcomes for scoring."""

from concurrent.futures import ThreadPoolExecutor

import numpy as np

from compare import predict_boundary, simulate

# isort: split
from observe import contiguous, propose
from reader import expand
from rebuild import recover


def score(bit, future, cal):
    base = future[cal].mean(axis=0)
    test = np.ones(len(future), bool)
    test[cal] = False
    y = future - base
    if bit is None:
        return np.inf, 0.0
    guesses = []
    for answer in [0, 1]:
        use = cal[bit[cal] == answer]
        guesses.append(y[use].mean(0) if len(use) else np.zeros(2))
    residual = y - np.asarray(guesses)[bit.astype(int)]
    train = (residual[cal] ** 2).sum()
    gain = 1 - (residual[test] ** 2).sum() / (y[test] ** 2).sum()
    return train, gain


def experiment(tag, raw, y, rr, obs, jobs, rng):
    n = y.shape[-2]

    def cases():
        for i, k, h in np.ndindex(len(raw), len(rr), 3):
            yield i, k, h, rng.choice(n, 64, replace=False)

    def test(item):
        i, k, h, cal = item
        points = y[i, k, h]
        rawbits, level = obs.read(obs.gate, points=points)
        first = expand(rawbits[level == 0], n)
        principal = np.linalg.eigh(np.cov(points.T))[1][:, -1]
        projection = points @ principal
        pca = projection > np.median(projection)
        height = points[:, 0] > np.median(points[:, 0])
        assert pca.sum() == height.sum() == n // 2
        state = 1
        valid = -1
        passed = -1
        local = None
        if len(first) == n // 2:
            order = np.array(recover(first))
            members = propose(points, order)[0]["local"]
            local = np.zeros(n, bool)
            local[members] = True
            j = predict_boundary(raw[i, h], n, 0.0)[1]
            passed = int(local[j % n] != local[(j + n // 2) % n])
            # Labels below are for evaluating performance, not choosing the split.
            d = (order - np.roll(order, 1)) % n
            state = 0 if np.all((d == 1) | (d == n - 1)) else 2
            valid = contiguous(members, n)
        future = y[i, k, h + 1]
        pc, gp = score(pca, future, cal)
        lc, gl = score(local, future, cal)
        _, gh = score(height, future, cal)
        return {
            "sample": tag,
            "centre": i,
            "radius": rr[k],
            "periods": simulate.STOPS[h],
            "n": n,
            "actual": state,
            "valid": valid,
            "weak_pass": passed,
            "pca": gp,
            "height": gh,
            "local_or_decline": gl,
            "local_or_pca": gl if state != 1 else gp,
            "checked_or_pca": gl if passed == 1 else gp,
            "calibrated": gl if lc < pc else gp,
            "chose_local": int(lc < pc),
        }

    with ThreadPoolExecutor(jobs) as pool:
        return list(pool.map(test, cases()))


def summarize_value(rows):
    result = {}
    for state, label in [(None, "all"), (0, "original"), (1, "incomplete"), (2, "wrong_complete")]:
        part = [r for r in rows if state is None or r["actual"] == state]
        if not part:
            continue
        fields = [
            "pca",
            "height",
            "local_or_decline",
            "local_or_pca",
            "checked_or_pca",
            "calibrated",
            "chose_local",
        ]
        result[label] = {"views": len(part), **{k: np.mean([r[k] for r in part]) for k in fields}}
    return result
