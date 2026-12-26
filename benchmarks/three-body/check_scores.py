"""Replay the saved networks on a rearranged 4 x 4 x 4 grid per candidate.

This check uses the original forward pass, predictions for individual held-out
states and a direct enumeration of guesses with and without three other readings.
"""

import os
import sys

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json
from pathlib import Path

import numpy as np

import pilot

HERE = Path(__file__).parent.resolve()
sys.path.insert(0, str(HERE.parent / "learned-influence"))
from learn import bid
from score import params, read


def price(batch, mode, flags):
    # One known level splits the example set into four equal groups.
    # The positions within each group are nuisance axes.
    x = batch.reshape(-1, 4, 4, 4).astype(float)
    vals = [bid(params(r), x, flags) for r in read("discrete") if r["mode"] == mode]
    return (2 if mode == "one" else 4) * np.mean(vals, axis=0).reshape(batch.shape[:2])


def ties(a):
    ok = np.abs(a - np.min(a, axis=1)[:, None]) <= 1e-12
    return ok / ok.sum(axis=1, keepdims=True)


def check(mode, labels, blocks, saved):
    one = mode == "one"
    levels = pilot.LEVEL
    batches = []
    incurred = []
    guesses = []
    blind = []
    for train in blocks.astype(bool):
        example, unseen = labels[:, train], labels[:, ~train]
        prices, losses, empirical = [], [], []
        for j in range(4):
            ids = levels[train, j].argsort(kind="stable")
            grouped = example[:, ids].reshape(96, 4, 16)
            prices.append(grouped)
            probabilities = grouped.mean(axis=2)
            report = (probabilities >= 0.5).astype(float) if one else probabilities
            forecast = report[:, levels[~train, j]]
            losses.append(((forecast - unseen) ** 2).mean(axis=1))
            empirical.append(((report[:, :, None] - grouped) ** 2).mean((1, 2)))
        rates = example.mean(1)
        if one:
            rates = (rates >= 0.5).astype(float)
        blind.append(((rates[:, None] - unseen) ** 2).mean(1))
        incurred.append(np.stack(losses, 1))
        batches.append(np.stack(prices, 1))
        guesses.append(np.stack(empirical, 1))

    batch = np.concatenate(batches)
    bids = price(batch, mode, [0, 1, 1])
    assert np.allclose(
        bids,
        pilot.predicted(batch.mean(-1), pilot.learned_curves()[mode]).mean(-1),
        rtol=0,
        atol=2e-14,
    )
    selection = ties(bids)
    factor = 1 if one else 4
    losses = np.concatenate(incurred) * factor
    choice_share = selection.reshape(64, 4, 24, 4).mean(0)
    fixed = losses.mean(0).argmin()
    check = {
        "no_reading": factor * np.concatenate(blind),
        "fixed": losses[:, fixed],
        "random": losses.mean(1),
        "analytic": (losses * ties(np.concatenate(guesses))).sum(1),
        "frozen": (losses * selection).sum(1),
    }
    np.testing.assert_allclose(choice_share, saved["partial"]["choice_share"], atol=2e-12)
    for k, loss in check.items():
        for observed, expected in [
            (loss.mean(), saved["partial"]["risk"][k]),
            (loss.reshape(64, 4, 24).mean((0, 2)), saved["partial"]["by_horizon"][k]),
            (loss.reshape(64, 4, 24).mean(0), saved["partial"]["by_phase_and_horizon"][k]),
        ]:
            np.testing.assert_allclose(observed, expected, rtol=0, atol=2e-11)

    # Complete tables. Compute reductions in error using the actual full vectors.
    for j in range(4):

        def optimal_loss(features):
            _, bins = np.unique(features, axis=0, return_inverse=True)
            bins = bins.reshape(-1)
            prob = np.stack([labels[:, bins == k].mean(1) for k in range(bins.max() + 1)], 1)
            forecasts = prob[:, bins]
            if one:
                forecasts = forecasts >= 0.5
            return ((2 if one else 4) * (labels - forecasts) ** 2).mean(1).reshape(4, 24)

        before = optimal_loss(np.zeros((256, 1)))
        first = before - optimal_loss(levels[:, [j]])
        last = optimal_loss(np.delete(levels, j, axis=1))
        for a, name in [(first, "first_gain"), (last, "last_gain")]:
            np.testing.assert_allclose(
                a, np.array(saved["complete"][name])[:, :, j], rtol=0, atol=2e-11
            )
    print(mode, len(bids) * 4, "candidate bids per network and all held-out scores agree")


if __name__ == "__main__":
    ticks = np.loadtxt(HERE / "data/ticks.csv", dtype=int, delimiter=",")
    y = pilot.labels(ticks).reshape(96, 256).astype(float)
    results = json.loads((HERE / "data/results.json").read_text())
    for name in ["one", "two"]:
        check(name, y, pilot.blocks(), results[name])
