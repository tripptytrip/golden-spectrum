"""Tests fixed in test-plan.md. Run from a directory containing data/model.json."""

import csv
import gzip
import itertools as it
import json
from math import comb
from random import Random

import flow
from policy import DATA, ONE, RUNNER, UNITS, choose, predict, request
from train import profiles


def pairs(n):
    return list(it.combinations(range(n), 2))


def costs(p):
    plans = {
        "learned": choose(p),
        "star": choose(p, mode="star"),
        "clique": choose(p, mode="clique"),
        "single": choose(p, units=ONE),
        "runner": choose(p, order=RUNNER),
        "first": choose(p, units=UNITS[:1]),
    }
    return {k: v[0] for k, v in plans.items()}


def sums(p):
    totals = [0] * (1 << len(p))
    for i in range(1, len(totals)):
        low = i & -i
        totals[i] = totals[i ^ low] + p[low.bit_length() - 1]
    return totals


def obstruction(adj):
    # A set sends more mass than its neighbourhood can receive. It suffices
    # to test independent sets. Nothing here assumes any query shape.
    for mask in range(1, 1 << len(adj)):
        neighbours = 0
        for i, a in enumerate(adj):
            if mask >> i & 1:
                neighbours |= a
                if mask & neighbours:
                    break
        else:
            yield mask, neighbours


def recount_training():
    with gzip.open(DATA / "training.csv.gz", "rt") as f:
        cases = list(csv.DictReader(f))
    for row in cases:
        p = tuple(map(int, row["counts"].split()))
        roles = row["roles"]
        adj = [
            sum(1 << j for j, b in enumerate(roles) if i != j and a + b not in ("CC", "CP", "PC"))
            for i, a in enumerate(roles)
        ]
        v = sums(p)
        diff = any(v[x] > v[y] for x, y in obstruction(adj))
        assert diff == bool(int(row["distinguishes"])) == predict(p, roles)
    return len(cases)


def catalogue(n):
    ed = pairs(n)
    price = {}
    for mask in range(1 << len(ed)):
        adj = [0] * n
        for i, (a, b) in enumerate(ed):
            if not (mask >> i) & 1:
                adj[a] |= 1 << b
                adj[b] |= 1 << a
        for x, y in obstruction(adj):
            price[x, y] = min(price.get((x, y), len(ed)), mask.bit_count())
    return sorted((v, x, y) for (x, y), v in price.items())


def direct_search(p):
    n = len(p)
    available = set(pairs(n))
    checked = 0
    for k in range(len(available) + 1):
        for query in it.combinations(sorted(available), k):
            allowed = [[] for _ in p]
            for i, j in available.difference(query):
                allowed[i].append(j)
                allowed[j].append(i)
            checked += 1
            if not flow.can_hide(p, allowed):
                return k, checked
    raise AssertionError


def small():
    file = DATA / "small.csv"
    rows = []
    info = {}
    for n in (4, 5, 6):
        cat = catalogue(n)
        pp = [p for p in profiles(n, 20) if sum(p) > 12]
        checked = attempts = 0
        samples = {i * (len(pp) - 1) // 7 for i in range(8)}
        for j, p in enumerate(pp):
            tot = sums(p)
            optimum = next(k for k, x, y in cat if tot[x] > tot[y])
            trial = costs(p)
            assert trial["learned"] == optimum
            for units, order in [(UNITS, "CPO"), (ONE, "CPO"), (UNITS, RUNNER)]:
                assert flow.distinguish(p, request(p, choose(p, units, order), order))
            count = 0
            if j in samples:
                result, count = direct_search(p)
                assert result == optimum
                checked += 1
                attempts += count
            rows.append(
                dict(counts=" ".join(map(str, p)), optimal=optimum, **trial, direct_masks=count)
            )
        info[n] = dict(
            profiles=len(pp),
            graphs=1 << comb(n, 2),
            distinct_witnesses=len(cat),
            direct_checks=checked,
            direct_masks=attempts,
        )
    with file.open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return dict(
        sizes=info, n=len(rows), optimal={k: sum(r[k] == r["optimal"] for r in rows) for k in trial}
    )


def large():
    rng = Random(261226301)
    cases = []
    for n in (32, 100, 256):
        for i in range(80):
            p = [rng.randint(1, 1000) for _ in range(n)]
            if i % 2:
                p[0] = sum(p[1:]) - (i // 2) % 2
            rng.shuffle(p)
            cases.append((["ordinary", "tie", "ordinary", "near"][i % 4], p))
    cases.extend([("equal", [1] * 100), ("designed", [2200] * 2 + [70] * 20 + [4] * 1000)])
    results = []
    for idx, (kind, p) in enumerate(cases):
        n = len(p)
        pred = choose(p)
        roles = request(p, pred)
        assert predict(p, roles) and flow.distinguish(p, roles)
        assert pred == choose([173 * x for x in p])
        # Random assignments, including small and large cores, star and clique queries.
        s = 1 if idx % 3 == 0 else rng.randrange(1, n)
        u = rng.randrange(1, n - s + 1) if s == 1 or idx % 3 else 0
        shuffled = list("C" * s + "P" * u + "O" * (n - s - u))
        rng.shuffle(shuffled)
        alt = "".join(shuffled)
        answer = flow.distinguish(p, alt)
        assert predict(p, alt) == answer
        results.append(
            dict(
                kind=kind,
                counts=p,
                proposed=pred,
                roles=roles,
                costs=costs(p),
                random_roles=alt,
                forced=answer,
                one_on_random=predict(p, alt, ONE),
            )
        )
    (DATA / "large.json").write_text(json.dumps(results, separators=(",", ":")) + "\n")
    return dict(
        n=len(results),
        positive_on_random=sum(r["forced"] for r in results),
        single_correct=sum(r["one_on_random"] == r["forced"] for r in results),
        optimal={
            k: sum(r["costs"][k] == r["proposed"][0] for r in results) for k in results[0]["costs"]
        },
        designed=results[-1]["costs"],
        design=results[-1]["proposed"],
    )


def width_cost(n, k):
    if k == 1:
        return None
    return 1 if 2 * k > n else (n - 2) // (k - 1) + 1


def panels():
    results = {}
    for n in [4, 6, 8]:
        # Every permutation with no fixed point is a possible hidden even law.
        # Record the laws excluded by each panel as a bitset.
        perms = [p for p in it.permutations(range(n)) if all(i != j for i, j in enumerate(p))]
        everything = (1 << len(perms)) - 1
        cover = {}
        for a, b in pairs(n):
            cover[a, b] = int("".join("1" if p[a] == b or p[b] == a else "0" for p in perms), 2)
        for k in range(2, n + 1):
            panels = list(it.combinations(range(n), k))
            sets = []
            for panel in panels:
                mask = 0
                for edge in it.combinations(panel, 2):
                    mask |= cover[edge]
                sets.append(mask)
            checks = 0
            for q in range(1, len(sets) + 1):
                wins = 0
                for indices in it.combinations(range(len(sets)), q):
                    checks += 1
                    union = 0
                    for idx in indices:
                        union |= sets[idx]
                    if union == everything:
                        if not wins:
                            first = [panels[z] for z in indices]
                        wins += 1
                if wins:
                    break
            assert q == width_cost(n, k)
            results[f"{n}-{k}"] = dict(
                q=q, tested=checks, wins=wins, first=first, permutations=len(perms)
            )
    with (DATA / "widths.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["width", "minimum_exact_panels"])
        for k in range(1, 101):
            w.writerow([k, width_cost(100, k)])
    return results


def main():
    info = {}
    for f in [recount_training, small, panels, large]:
        result = f()
        print(f.__name__, result, flush=True)
        info[f.__name__] = result
    (DATA / "evaluation.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
