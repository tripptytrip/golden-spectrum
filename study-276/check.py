"""Check the two offline examples and published arithmetic with Python 3.10+."""

import csv
import json
import math
import re
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDERS = ["".join(t) for t in permutations("2345")]


def example(name):
    page = (HERE / "experiments" / name).read_text(encoding="utf-8")
    (payload,) = re.findall(
        r'<script id="example" type="application/json">(.*?)</script>', page, re.S
    )
    data = json.loads(payload)
    assert data["orders"] == ORDERS
    return data


def prices(seen):
    def price(order):
        for fee in range(5):
            if any(ORDERS[j][: 4 - fee] == order[: 4 - fee] for j in seen):
                return fee

    return [price(order) for order in ORDERS]


def best(table, indices):
    return set.intersection(
        *[
            {j for j, score in enumerate(table[i]) if score == max(table[i])}
            for i in indices
        ]
    )


def proof(table, seen, path):
    """Find the minimum bill independently, then verify every recorded prefix."""
    costs = prices(seen)
    available = [i for i in range(24) if i not in seen]
    survivors = best(table, seen)
    assert survivors and len(set(path)) == len(path) and set(path) <= set(available)
    assert best(table, seen + path[:-1]) and not best(table, seen + path)
    # One revealed loss per original survivor is always sufficient.
    price, rows = min(
        (sum(costs[i] for i in ids), ids)
        for k in range(1, len(survivors) + 1)
        for ids in combinations(available, k)
        if not best(table, seen + list(ids))
    )
    return price, list(rows), sum(costs[i] for i in path)


def check_examples():
    games = example("matched-games.html")["games"]
    assert len(games) == 2
    for g, n, minimum, paid in zip(games, [10, 16], [4, 7], [11, 7], strict=True):
        a, b, s = g["a"], g["b"], g["same"]
        assert len(a) == len(b) == 24
        assert s == [i for i in range(24) if a[i] == b[i]] and len(s) == n
        assert best(a, range(24)) and not best(b, range(24))
        fee = prices(s)
        assert fee == g["prices"]
        separate = min((fee[i], i) for i in range(24) if a[i] != b[i])
        assert separate == (g["separate"], g["example"]) and separate[0] == 3
        assert proof(b, s, g["path"]) == (g["prove"], g["best"], paid)
        assert g["prove"] == minimum
        if n == 10:
            assert best(a, s) == {0}
            assert best(b, s + [ORDERS.index("2345")]) == {0}
            assert not best(b, s + [ORDERS.index("5234")])
        else:
            assert all(len(set(a[i])) == 1 for i in s)
        print(
            f"{n} shared orders, separation {separate[0]}, minimum direct proof {minimum}, recorded bill {paid}"
        )
    d = example("missing-order.html")
    s = d["seen"]
    assert len(s) == 4 and best(d["rows"], s) == {2} and prices(s) == d["price"]
    assert proof(d["rows"], s, d["trace"]) == (3, d["oracle"], 3)
    assert [ORDERS[i] for i in d["trace"]] == ["2453"]
    assert best(d["rows"], s + [i for i, c in enumerate(prices(s)) if c == 2])
    print("Development example, order 2453 proves conflict at the minimum price of 3")


def table(name):
    with (HERE / "evidence" / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def close(x, y):
    assert math.isclose(x, y, abs_tol=1e-7, rel_tol=1e-10), (x, y)


def check_results():
    rules, budgets = table("by-rule.csv"), table("budgets.csv")
    assert len(rules) == 60 and len(budgets) == 96
    for sample, reps, eligible, conflicts, games, target in [
        ("random", 8, 16433, 577, 78, [107, 93, 102, 85]),
        ("block", 4, 8315, 387, 79, [49, 52, 49, 50]),
    ]:
        rows = [r for r in rules if r["sample"] == sample]

        def total(k):
            return math.fsum(float(r[k]) for r in rows)

        assert {int(r["rule"]) for r in rows} == set(range(1, 31))
        assert Counter(r["stratum"] for r in rows) == dict(
            single=8, combined=8, beyond=8, additional=6
        )
        assert total("retained_games") == 1044 and total("eligible") == eligible
        assert total("conflicts") == conflicts and total("conflict_games") == games
        for r in rows:
            assert (
                0
                <= int(r["conflicts"])
                <= int(r["eligible"])
                <= 2 * reps * int(r["retained_games"])
            )
            for p in ["neural", "counts", "undivided", "cheapest", "diverse"]:
                cost, units = int(r[p + "_price"]), int(r[p + "_replays"])
                assert 2 * units <= cost <= 4 * units and cost >= int(r["minimum"])
                assert (
                    int(r[p + "_first"]) <= int(r["one_needed"]) <= int(r["conflicts"])
                )
        print(
            f"{sample} · {conflicts} hidden conflicts in {eligible} eligible views of {int(total('eligible_games'))} games"
        )
        for k in ["neural", "counts"]:
            close(total(k + "_alerts"), eligible // 10)
            capture = total(k + "_captured") / conflicts
            print(
                f"  Top tenth, {k} captures {capture:.1%}, Brier {total(k + '_squared_error') / eligible:.5f}"
            )
        for k in [
            "neural_price",
            "counts_price",
            "cheapest_price",
            "diverse_price",
            "undivided_price",
            "uniform",
            "minimum",
        ]:
            print(f"  {k} per conflict {total(k) / conflicts:.2f}")
        saving = total("counts_price") - total("neural_price")
        print(
            f"  Saving on conflicts {saving / total('counts_price'):.2%}, overall {saving / (total('counts_price') + total('safe_cost')):.2%}"
        )
        if sample == "random":
            assert (
                total("one_needed") == 455
                and total("neural_first") == 150
                and total("neural_minimum") == 141
            )
            assert total("neural_price") + total("safe_cost") == 1011935
            assert total("counts_price") + total("safe_cost") == 1014292
            assert (
                total("conflict_tables") == 102
                and sum(int(r["conflicts"]) > 0 for r in rows) == 25
            )
            for k in ["neural", "counts", "uniform", "cheapest"]:
                print(f"  Shuffled {k} {total('shuffled_' + k) / conflicts:.2f}")
        for (ranking, choice), hits in zip(
            product(["neural", "counts"], repeat=2), target, strict=True
        ):
            cols = [
                r
                for r in budgets
                if (r["sample"], r["ranking"], r["choice"]) == (sample, ranking, choice)
            ]

            def add(k):
                return sum(int(r[k]) for r in cols)

            assert (
                len({(r["condition"], r["repeat"]) for r in cols})
                == len(cols)
                == 2 * reps
            )
            assert add("eligible") == eligible and add("hits") == hits
            for r in cols:
                assert (
                    0
                    <= int(r["hits"])
                    <= int(r["in_pool"])
                    <= int(r["probes"])
                    <= int(r["eligible"])
                )
                assert (
                    int(r["spend"]) <= int(r["budget"]) == 2 * int(r["eligible"]) // 5
                )
            print(
                f"  {ranking}/{choice} confirmed {hits} for {add('spend')} of {add('budget')} units"
            )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run Python without optimisation to enable checks.")
    check_examples()
    check_results()
    print("Study 276 example and aggregate checks passed.")
