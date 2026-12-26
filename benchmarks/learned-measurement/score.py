"""Score the December 23 frozen choices and anonymous policy without refitting."""

import csv
import gzip
import io
import json

import numpy as np

from choose import MENUS, check, model
from net import anonymous, pick
from world import DATA, NOISE, draw

N = 128
KS = (4, 16, 64)
BASES = (2, 3)


def fixed():
    with (DATA / "choices.csv").open() as f:
        rows = list(csv.DictReader(f))
    keys = {(r["menu"], int(r["t"])): r for r in rows}
    assert len(keys) == len(rows) == 92
    results = {}
    for menu, (targets, x) in MENUS.items():
        for base in BASES if menu == "switch" else [2]:
            powers = base ** np.arange(1, 10)
            answers = [int(x[np.any(x[:, None] * powers == t, axis=1)].item()) for t in targets]
            records = [keys[menu, int(t)] for t in targets]
            results[f"{menu}-{base}"] = {
                "n": len(targets),
                "candidates": len(x),
                **{
                    s: sum(int(r[s]) == a for r, a in zip(records, answers, strict=True))
                    for s in ("size", "line", "nearest", "s0", "s1", "s2")
                },
            }
    return keys, results


def infer(w, x, y):
    count, length, k = x.shape
    rows = np.stack([x, np.broadcast_to(y[:, None], x.shape)], axis=-1).reshape(count * length, k, 2)
    return np.concatenate(
        [anonymous(w, rows[start : start + 512]) for start in range(0, len(rows), 512)]
    ).reshape(count, length)


def rank(hist, order, weights, sel):
    # Inputs are paired readings in random order, without sizes or a population indicator.
    y = hist[:, :, -1]
    x = np.take_along_axis(hist[:, :, :-1].transpose(0, 2, 1), order[:, :, None], axis=1)
    first = infer(weights[sel], x, y)
    strength = np.linalg.norm(x, axis=2)
    scores = dict(
        net=first,
        cosine=(x * y[:, None]).sum(2) / strength / np.linalg.norm(y, axis=1)[:, None],
        signs=(np.sign(x) * np.sign(y[:, None])).sum(2),
        spread=strength,
        shuffle=infer(weights[sel], x, np.roll(y, 1, axis=0)),
        random=np.ones_like(strength),
    )
    if y.shape[1] == 16:
        for i, w in enumerate(weights):
            scores[f"a{i}"] = first if i == sel else infer(w, x, y)
    actions = {}
    for name, z in scores.items():
        idx = pick(z)
        actions[name] = (order[np.arange(N), idx], np.where(z[np.arange(N), idx] < 0, -1, 1))
    return actions


def panel(t, base, n, record, weights, sel):
    x = MENUS[record["menu"]][1]
    perm = np.random.default_rng([231226861, t, n]).random((N, len(x))).argsort(axis=1)
    old, _ = draw(np.random.default_rng([231226862, t, n, base]), np.r_[x, t], N * max(KS), base, n)
    old = old.reshape(N, max(KS), len(x) + 1)
    decisions = {k: rank(old[:, :k], perm, weights, sel) for k in KS}
    chosen = int(record["size"])
    one = np.ones(N, dtype=int)
    assert (x == chosen).sum() == (base * x == t).sum() == 1
    for d in decisions.values():
        d["sizes"] = (one * np.flatnonzero(x == chosen).item(), one * (2 * int(record["same"]) - 1))
        d["oracle"] = (one * np.flatnonzero(base * x == t).item(), one)
    # Independent specimens are generated only after decisions are recorded.
    now, truth = draw(np.random.default_rng([231226863, t, n, base]), np.r_[x, t], N, base, n)
    for k, d in decisions.items():
        for name, (ix, orientation) in d.items():
            reading = now[np.arange(N), ix]
            for i in range(N):
                yield (n, t, base, k, i, name, x[ix[i]], orientation[i], reading[i], truth[i, -1])


def summarize(rows):
    stats = {}
    for n, t, b, k, i, name, x, s, v, y in rows:
        group = f"{'original' if t == 176 else 'switch'}-{n}-{k}"
        r = stats.setdefault(group, {}).setdefault(name, dict(total=0, exact=0, direction=0))
        r["total"] += 1
        r["exact"] += int(b * x == t)
        r["direction"] += int(s * v * y > 0)
    return stats


def previous(record):
    x = MENUS["interior"][1]
    delta = np.log2(x / 88)
    bump = np.maximum(0, 1 - ((delta - delta.round()) / 0.1) ** 2) ** 2
    size = int(record["size"])
    result = {}
    for n, sd in NOISE.items():
        rng = np.random.default_rng([231226864, n])
        beta = np.repeat([0, 1, 2], 800)
        sign = np.tile([-1, 1], 1200)
        acts = dict(
            size=np.full(2400, size),
            ordinary=np.full(2400, 96),
            random=rng.choice(x, 2400),
            oracle=np.full(2400, 88),
        )
        mean = 0.5 * sign[:, None] * (x / 88) ** beta[:, None] * bump
        readings = mean + rng.normal(0, np.sqrt(2 / n) * sd, mean.shape)
        result[str(n)] = {"n": len(sign)}
        for label, sizes in acts.items():
            direction = (2 * int(record["same"]) - 1) if label == "size" else 1
            result[str(n)][label] = int(
                (direction * sign * readings[np.arange(len(sign)), np.searchsorted(x, sizes)] > 0).sum()
            )
    return result


def main():
    check()
    check("data/choices.sha256")
    records, sizes = fixed()
    weights, sel = model("anonymous")
    rows = []
    for n in NOISE:
        for t in [176, *map(int, MENUS["switch"][0])]:
            for base in [2] if t == 176 else BASES:
                label = "interior" if t == 176 else "switch"
                rows.extend(panel(t, base, n, records[label, t], weights, sel))
        print("Completed", n, flush=True)
    report = dict(sizes=sizes, original_bump=previous(records["interior", 176]), panels=summarize(rows))
    f = io.StringIO()
    out = csv.writer(f, lineterminator="\n")
    out.writerow(
        [
            "repeats",
            "target",
            "base",
            "history",
            "id",
            "method",
            "choice",
            "orientation",
            "observed",
            "latent",
        ]
    )
    out.writerows(rows)
    (DATA / "trials.csv.gz").write_bytes(gzip.compress(f.getvalue().encode(), compresslevel=6, mtime=0))
    (DATA / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(report["sizes"], report["original_bump"])
    for g, v in report["panels"].items():
        print(g, v["net"]["total"], {k: [s["exact"], s["direction"]] for k, s in v.items()})


if __name__ == "__main__":
    main()
