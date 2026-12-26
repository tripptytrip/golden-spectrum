"""Test discovered partitions on later simulations. No outcome enters discovery."""

import numpy as np

from evaluate import expected


def test_one(cuts, stages, y, training):
    # y is n by horizons by output coordinates
    n, t, d = y.shape
    y = y - y[training].mean(0, keepdims=True)
    yr = y.reshape(n, -1)
    probe = cuts.astype(float)
    num = probe[:, training].sum(1)
    denom = len(training) - num
    base = yr[training].mean(0)
    yes_sum = probe[:, training] @ yr[training]
    mean1 = np.divide(
        yes_sum,
        num[:, None],
        out=np.broadcast_to(base, yes_sum.shape).copy(),
        where=num[:, None] > 0,
    )
    mean0 = np.divide(
        len(training) * base - yes_sum,
        denom[:, None],
        out=np.broadcast_to(base, yes_sum.shape).copy(),
        where=denom[:, None] > 0,
    )
    # Weighted between-group sum of squares on the 64 available outcomes.
    train_value = (num * denom / len(training))[:, None] * ((mean0 - mean1) ** 2).reshape(
        -1, t, d
    ).sum(2)

    def choose(mask):
        z = train_value.copy()
        z[~mask] = -np.inf
        top = z.max(0)
        ok = z >= top - 1.0e-12 * (top + 1.0e-16)
        return ok / ok.sum(0)

    early = choose(stages == 0)
    two = choose(stages < 2)
    any_level = choose(stages >= 0)
    # No choice below depends on test cases.
    test = np.ones(n, dtype=bool)
    test[training] = False
    residual = yr[test] - base
    sq = (residual**2).sum(0).reshape(t, d).sum(1)
    counts = probe[:, test].sum(1)[:, None]
    s = probe[:, test] @ residual
    b1 = mean1 - base
    b0 = mean0 - base
    reduction = (
        2 * s * b1 - counts * b1**2 + 2 * (residual.sum(0) - s) * b0 - (test.sum() - counts) * b0**2
    )
    gained = reduction.reshape(-1, t, d).sum(2) / sq
    return np.column_stack(
        [
            gained[stages == 0].mean(0),
            (early * gained).sum(0),
            (any_level * gained).sum(0),
            any_level[stages > 0].sum(0),
            any_level[stages > 1].sum(0),
            sq / test.sum(),
            (two * gained).sum(0),
            (any_level * stages[:, None]).sum(0) + 1,
        ]
    )


def forecasts(matched, lookup, seed=953808, validate=True):
    rng = np.random.default_rng(seed)
    truth = expected(512)
    true_bank = np.vstack(truth)
    true_stage = np.repeat(np.arange(len(truth)), list(map(len, truth)))
    by_case = []
    for i, cases in enumerate(matched):
        x, stage = lookup(i)
        train = rng.choice(512, 64, replace=False)
        y = cases.transpose(1, 0, 2)
        r = test_one(x, stage, y, train)
        # Exact comparison on the same samples with the full known catalogue.
        if validate:
            direct = test_one(true_bank, true_stage, y, train)
            np.testing.assert_allclose(r, direct, atol=1.0e-10, rtol=0.0)
            if i in [0, 1, 2, 552, 553, 554, 575]:
                slow = brute(x, stage, y, train)
                np.testing.assert_allclose(r, slow, atol=1.0e-10, rtol=0.0)
        by_case.append(r)
    return np.array(by_case)


def summarize(a):
    random, first, full, next_wave, higher, _sq, two, _depth = a.transpose(2, 0, 1)
    gain = full - first
    return {
        "random": random.mean(),
        "first": first.mean(),
        "full": full.mean(),
        "wins": (gain > 1.0e-10).sum(),
        "losses": (gain < -1.0e-10).sum(),
        "called_deeper": next_wave.sum(),
        "beyond_two": higher.sum(),
        "two": two.mean(),
        "extra_wins": (full - two > 1.0e-10).sum(),
        "extra_losses": (full - two < -1.0e-10).sum(),
        "by_size": a.reshape(192, 3, 4, -1).mean(0),
        "mean_gain_excluding_centre_184": np.delete(gain.reshape(192, 3, 4), 184, axis=0).mean(),
        "mean_gain_excluding_witness": np.delete(gain.ravel(), (184 * 3 + 2) * 4 + 2).mean(),
        "selected_witness": a[184 * 3 + 2, 2],
        "max_gain": gain.max(),
        "max_loss": gain.min(),
    }


def brute(cuts, stages, y, training):
    """Direct group means and errors to check the vectorised calculations."""
    test = np.setdiff1d(np.arange(len(y)), training)
    base = y[training].mean(0)
    reference = ((y[test] - base) ** 2).sum((0, 2))
    train_errors = []
    gains = []
    for bit in cuts:
        prec = []
        for value in [0, 1]:
            use = training[bit[training] == value]
            prec.append(y[use].mean(0) if len(use) else base)
        predicted = np.array(prec)[bit.astype(int)]
        train_errors.append(((predicted[training] - base) ** 2).sum((0, 2)))
        gains.append(1 - ((predicted[test] - y[test]) ** 2).sum((0, 2)) / reference)
    train_values = np.array(train_errors)
    gains = np.array(gains)

    def best(bound):
        peak = train_values[stages < bound].max(0)
        winners = (stages[:, None] < bound) & (train_values >= peak - 1.0e-12 * (peak + 1.0e-16))
        return winners / winners.sum(0)

    early, pair, full = best(1), best(2), best(len(stages) + 1)
    return np.column_stack(
        [
            gains[stages == 0].mean(0),
            (gains * early).sum(0),
            (gains * full).sum(0),
            full[stages > 0].sum(0),
            full[stages > 1].sum(0),
            reference / len(test),
            (gains * pair).sum(0),
            (full * (stages[:, None] + 1)).sum(0),
        ]
    )
