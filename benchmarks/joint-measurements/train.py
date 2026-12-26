"""Fit two shared threshold units and an ordering on small exact probability tables."""

import csv
import gzip
import io
import itertools as it
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
ROLES = "CPO"  # core, partner, omitted
UNITS = [(*w, bias) for w in it.product((-1, 0, 1), repeat=4) for bias in (0, 1)]


def profiles(n, cap):
    """Descending partitions with positive entries. The denominator is their sum."""

    def visit(prefix, left, prev):
        r = n - len(prefix)
        if not r:
            if 2 * prefix[0] <= sum(prefix):
                yield prefix
            return
        for v in range(1, min(prev, left - r + 1) + 1):
            yield from visit((*prefix, v), left - v, v)

    yield from visit((), cap, cap)


def assignments(n):
    for r in it.product(ROLES, repeat=n):
        if "C" in r and n - r.count("O") > 1:
            yield "".join(r)


def views(counts, roles):
    core = sum(x for x, role in zip(counts, roles, strict=True) if role == "C")
    omit = sum(x for x, role in zip(counts, roles, strict=True) if role == "O")
    partners = sorted(x for x, role in zip(counts, roles, strict=True) if role == "P")
    return core, tuple(partners), omit


def accept(unit, view):
    a, b, c, d, bias = unit
    core, partners, omit = view
    fixed = a * core + c * sum(partners) + d * omit + bias
    return any(fixed + (b - c) * x > 0 for x in partners or (0,))


def hidden(counts, roles):
    """Bipartite matching of individual tokens, using no aggregate threshold."""
    owner = [i for i, n in enumerate(counts) for _ in range(n)]
    permitted = []
    for i, role in enumerate(roles):
        permitted.append(
            [v for v, j in enumerate(owner) if i != j and role + roles[j] not in ("CC", "CP", "PC")]
        )
    match = [-1] * len(owner)

    def extend(i, seen):
        for j in permitted[owner[i]]:
            if j in seen:
                continue
            seen.add(j)
            if match[j] < 0 or extend(match[j], seen):
                match[j] = i
                return True
        return False

    return all(extend(i, set()) for i in range(len(owner)))


def fit_masks(examples):
    masks = []
    for u in UNITS:
        flags = [accept(u, v) for _, _, v, _ in examples]
        val = int("".join(map(str, map(int, flags))), 2)
        masks.append(val)
    truth = int("".join(str(int(t)) for _, _, _, t in examples), 2)
    singles = [(m ^ truth).bit_count() for m in masks]
    pairs = [
        (((masks[i] | masks[j]) ^ truth).bit_count(), i, j)
        for i in range(len(UNITS))
        for j in range(i, len(UNITS))
    ]
    err, first, second = min(pairs)
    return dict(
        units=[UNITS[first], UNITS[second]],
        errors=err,
        pairs=len(pairs),
        tied=[[UNITS[i], UNITS[j]] for e, i, j in pairs if e == err],
        one=dict(
            unit=UNITS[singles.index(min(singles))],
            errors=min(singles),
            tied=singles.count(min(singles)),
        ),
    )


def order_fit(examples):
    successful = {(p, r) for p, r, _, ok in examples if ok}
    keys = {(p, r.count("C"), r.count("P")) for p, r in successful}
    scores = {}
    for order in it.permutations(sorted(ROLES)):

        def assign(n, s, u, order=order):
            sizes = dict(C=s, P=u, O=n - s - u)
            return "".join(k * sizes[k] for k in order)

        scores["".join(order)] = sum((p, assign(len(p), s, u)) in successful for p, s, u in keys)
    return dict(tasks=len(keys), scores=scores, selected=max(scores, key=scores.get))


def main():
    examples = []
    summary = {}
    buffer = io.StringIO()
    out = csv.writer(buffer, lineterminator="\n")
    out.writerow(["counts", "roles", "distinguishes"])
    for n in (4, 5, 6):
        pp = list(profiles(n, 12))
        rr = list(assignments(n))
        for p in pp:
            for r in rr:
                t = not hidden(p, r)
                examples.append((p, r, views(p, r), t))
                out.writerow([" ".join(map(str, p)), r, int(t)])
        summary[n] = [len(pp), len(rr)]
    info = dict(
        profiles_and_roles=summary,
        n=len(examples),
        positive=sum(t for _, _, _, t in examples),
        model=fit_masks(examples),
        order=order_fit(examples),
    )
    (DATA / "training.csv.gz").write_bytes(gzip.compress(buffer.getvalue().encode(), mtime=0))
    (DATA / "model.json").write_text(json.dumps(info, indent=2) + "\n")
    print(json.dumps(info))


if __name__ == "__main__":
    main()
