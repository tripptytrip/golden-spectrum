"""Integer checks on all paths, including rare prefixes, and empirical replay checks."""

import json
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np

from fit import replay
from partial import masked
from product import records
from protocol import ROOT, configure
from transfer import newtask
from world import words


def exact_values(w):
    # Binary floating-point parameters are exact rationals with a common
    # power-of-two denominator. Divide the buttons into two groups to avoid
    # forming an intermediate integer tensor with seven large dimensions.
    n, r, k = w.shape
    assert (n, r, k) == (7, 4, 24)
    scale = max(float(x).as_integer_ratio()[1] for x in w.ravel())
    exact = np.array([int(F(float(x)) * scale) for x in w.ravel()], dtype=object).reshape(w.shape)

    def factors(w):
        x = words(len(w))
        return w[np.arange(len(w))[:, None], x.T].prod(axis=0)

    return (factors(exact[3:]) @ factors(exact[:3]).T).ravel(), scale**n


def verify_case(folder, layout):
    w = np.load(folder / f"outcome-{layout}.npy", allow_pickle=False)
    pred, den = exact_values(w)
    x = words(7)
    y, h = newtask(layout).truth(x)
    diff = pred - y.astype(object) * den
    assert max(abs(diff)) < den
    sq = diff * diff
    depths = (h >= 0).sum(axis=1)
    prefix = np.zeros(len(x), dtype=int)
    worst = F(0)
    # 16 times the unnormalised variance for a fixed setting of the six
    # other colours. Repeat the fibre value for each of its four members.
    # Use integers even for the squares of the rescaled network predictions.
    effects = []
    for j in range(7):
        v = pred.reshape((-1, 4, 4**j))
        spread = 4 * (v * v).sum(axis=1) - v.sum(axis=1) ** 2
        effects.append(np.repeat(spread[:, None, :], 4, axis=1).ravel())
    remaining = np.stack(effects).sum(axis=0)
    worst_count = F(0)
    sum_count = F(0)
    worst_visit = F(0)
    checked = 0
    for t in range(int(depths.max()) + 1):
        live = np.where(depths >= t)[0]
        _, inv, c = np.unique(prefix[live], return_inverse=True, return_counts=True)
        assert np.all(c == 4 ** (7 - t))
        checked += len(c)
        loss = np.zeros(len(c), dtype=object)
        np.add.at(loss, inv, sq[live])
        assert all(100 * a < int(num) * den**2 for a, num in zip(loss, c, strict=True))
        worst = max(worst, F(int(max(loss)), int(c[0]) * den**2))
        # Summing effects of the unread buttons estimates the conditional
        # expected length, not the eventual length of every continuation.
        unit = 16 * den**2
        errors = np.zeros(len(c), dtype=object)
        diff_count = remaining[live] - (depths[live] - t).astype(object) * unit
        np.add.at(errors, inv, diff_count)
        div = int(c[0]) * unit
        worst_count = max(worst_count, F(int(max(abs(errors))), div))
        sum_count += F(int(sum(abs(errors))), div)
        assert worst_count < F(18, 1000)
        # Every prefix either stops or has one fixed next reading. Among
        # later unread buttons, the largest visit frequency must be <=5/8.
        next_button = h[live, t].astype(int)
        ncode = next_button + 1
        vote = np.bincount(8 * inv + ncode, minlength=len(c) * 8).reshape(-1, 8)
        assert np.all(vote.max(axis=1) == c)
        for j in range(7):
            later = np.flatnonzero(np.any(h[live, t + 1 :] == j, axis=1))
            count = np.bincount(inv[later], minlength=len(c))
            assert np.all(8 * count <= 5 * c)
            worst_visit = max(worst_visit, F(int(count.max()), int(c[0])))
        active = np.where(depths > t)[0]
        for j in range(7):
            just_read = active[h[active, t] == j]
            remaining[just_read] -= effects[j][just_read]
        prefix[active] = 4 * prefix[active] + x[active, h[active, t]]
    return dict(
        layout=layout,
        prefixes=checked,
        max_visit=str(worst_visit),
        max_count_error=str(worst_count),
        count_mae=str(sum_count / checked),
        max_mse=str(worst),
        max_rmse=float(worst) ** 0.5,
        outcomes=len(x),
    )


def moment_check(folder):
    # Enumerate completions directly. No use of hidden routing in the computation.
    w = np.load(folder / "outcome-4100.npy")
    exact, den = exact_values(w)
    f = np.array([float(v / den) for v in exact])
    rng = np.random.default_rng(224)
    count = 0
    for d in range(8):
        for _ in range(8):
            z = np.full(7, 4, dtype=int)
            z[rng.choice(7, d, replace=False)] = rng.integers(4, size=d)
            avg, later, now = records(z[None, :], w)
            ids = np.where(z == 4)[0]
            idx = np.minimum(z, 3)
            idx[ids] = 0
            rows = f[(idx @ 4 ** np.arange(7)) + words(len(ids)) @ 4**ids]
            np.testing.assert_allclose(avg[0], rows.mean(), atol=1e-11, rtol=0)
            for k, j in enumerate(ids):
                a = rows.reshape((-1, 4, 4**k))
                np.testing.assert_allclose(later[0, j], a.var(axis=1).mean(), atol=1e-11, rtol=0)
                np.testing.assert_allclose(now[0, j], a.mean(axis=(0, 2)).var(), atol=1e-11, rtol=0)
            count += 1
    return count


def partial_check():
    # Verify compatibility and follow-up counts by direct filtering.
    total = 0
    rng = np.random.default_rng(225)
    for mode in ("full", "proper", "three"):
        _, log, _, _ = masked(2100, mode)
        x, g, c = log
        y = g * (2 * c - 1)
        p, num, ids, obs, legal, mean, _, available = replay(log)
        for i in rng.choice(len(ids), size=128, replace=False):
            same = ((obs[i] == 4) | (x == obs[i])).all(axis=1)
            assert same.sum() == num[ids[i]]
            assert abs(y[same].mean() - mean[i]) < 1e-6
            for j in np.flatnonzero(obs[i] == 4):
                n = np.sum(same & (x[:, j] != 4))
                assert available[i, j] == n and legal[i, j] == (n > 0)
            total += 1
    return total


def twins():
    # A change of sign at every four-reading terminal. Inputs, group names
    # and which route is taken are unchanged.
    task = configure("main", 1100)[0]
    x = words(7)
    y, h = task.truth(x)
    deep = h[:, 3] >= 0
    leaves = np.unique(h[deep, 3])
    task.code[leaves] ^= 1
    other, alt = task.truth(x)
    assert np.array_equal(h, alt) and np.array_equal(y != other, deep)
    from itertools import combinations

    rows = []
    for k in range(5):
        distinguish = 0
        for mask in combinations(range(7), k):
            z = x[:, list(mask)] @ 4 ** np.arange(k)
            diff = np.bincount(z, weights=y - other)
            distinguish += int(bool(np.any(diff)))
        assert (distinguish > 0) == (k == 4)
        rows.append(distinguish)
    return dict(disagree=int(deep.sum()), distinguishing_subsets=rows)


def suite(folder, heads):
    a, b, c = map(F, heads[1]["weights"])
    assert 6 < a < 7 and 6 < b < 7 and 1 < c < 2
    cases = [verify_case(folder, i) for i in [*range(4100, 4112), *range(4200, 4208)]]
    return dict(
        certificates=cases, moments=moment_check(folder), partial=partial_check(), twins=twins()
    )


if __name__ == "__main__":
    out = suite(Path(sys.argv[1]), json.loads((ROOT / "data" / "cost.json").read_text()))
    (ROOT / "data" / "audit.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(len(out["certificates"]), sum(r["prefixes"] for r in out["certificates"]), out["twins"])
