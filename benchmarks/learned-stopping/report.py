"""Pool disjoint test halves across layouts. Each count is a layout–case pair."""

from fractions import Fraction as F

import numpy as np

import confirm
import follow
import gaps
from product import records
from protocol import ROOT
from transfer import newtask
from verify import read
from world import split


def printed(title, rows):
    count = sum(r["total"] for r in rows)

    def avg(key):
        return sum(r[key] * r["total"] for r in rows) / count

    print(
        f"{title:20} {count:7d} {round(count * avg('success')):7d} "
        f"{sum(r['exact_and_correct'] for r in rows):7d} {avg('readings'):.6f} {avg('payoff'):.6f}"
    )


def report():
    t = read("transfer")
    print("Withheld cases        total correct   exact    reads  payoff")
    for key in ("trained", "immediate", "empirical", "full_price"):
        printed(key, [r["results"][key]["held"] for r in t])
    for k in "2345":
        printed(
            "length " + k,
            [r["results"]["trained"]["by_length"][k] for r in t if k in r["bounds"]["lengths"]],
        )
    printed("trained, all inputs", [r["results"]["trained"]["full"] for r in t])
    a = read("audit")["certificates"]
    n = sum(r["prefixes"] for r in a)
    print("Number of prefixes", n, "worst conditional RMS", max(r["max_rmse"] for r in a))
    print(
        "Remaining readings. Maximum error",
        float(max(F(r["max_count_error"]) for r in a)),
        "mean absolute error",
        float(sum(F(r["count_mae"]) * r["prefixes"] for r in a) / n),
    )
    print("Smallest score margin", min(r["margins"]["trained"] for r in t))
    print("Layout 4100, withheld case 10")
    _, held = split(newtask(4100), 14100)
    with np.load(ROOT / "data" / "outcomes.npz") as f:
        w = f["outcome-4100"]
    g, a, b = read("cost")[1]["weights"]
    z = np.full((1, 7), 4)
    trail = []
    while True:
        mu, v, _ = records(z, w)
        score = np.where(z[0] == 4, a * v[0] + b, -np.inf)
        j = int(score.argmax())
        stop = abs(g * mu[0]) >= score[j]
        choice = ("+" if mu[0] > 0 else "-") if stop else "ABCDEFG"[j]
        print(" ".join(trail) or "—", round(mu[0], 4), round(v.max(), 4), choice)
        if stop:
            break
        z[0, j] = held[9, j]
        trail.append(choice + str(z[0, j]))
    print("Original value networks")
    for key in ("0", "ensemble", "empirical"):
        printed(key, [r["results"][key]["held"] for r in read("results") if r["name"] == "main"])
    follow.summary(read("follow"))
    confirm.describe(read("confirm"))
    print("Practice coverage, model, exact, total, accuracy, average length, net")
    gaps.describe(read("gaps"))


if __name__ == "__main__":
    report()
