import json
from concurrent.futures import ProcessPoolExecutor

from product import solve, train_head
from protocol import ROOT, configure


def learn(args):
    seed, ramp = args
    _, log, _, _ = configure("short", 1300)
    x, g, c = log
    w, loss = solve(log, 1300)
    p, trace = train_head(x, g * (2 * c - 1), w, seed=seed, ramp=ramp)
    return dict(layout=1300, seed=seed, ramp=ramp, loss=loss, weights=p.tolist(), trace=trace)


def compare(workers):
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(learn, [(i, r) for i in range(61, 66) for r in (False, True)]))


if __name__ == "__main__":
    out = compare(5)
    for h in out:
        print(h["seed"], h["ramp"], h["weights"], h["trace"][-1]["score"])
    (ROOT / "data" / "cost.json").write_text(json.dumps(out, indent=1) + "\n")
