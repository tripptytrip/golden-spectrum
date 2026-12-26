"""New runs of both unstructured learners at the same training and feedback budgets as before."""

import credit
import matched
from theory import write
from train import STEPS


def main():
    n = 100
    fits = []
    for seed in range(10, 20):
        wiring, counts = credit.environment(n, seed)
        outcomes = credit.learn(2 * n, seed, counts, 10 * STEPS)
        same, record = matched.environment(n, seed)
        assert (same == wiring).all()
        scalar = matched.learn(2 * n, record)
        for method, sets in (("credit", outcomes), ("matched", scalar)):
            for t, f in sets.items():
                fits.append(
                    dict(method=method, n=n, step=int(t), seed=seed, wiring=wiring.tolist(), **f)
                )
                active = [f["logits"][i] > 0 for i in wiring]
                print(
                    seed,
                    method,
                    t,
                    sum(active[:n]),
                    sum(active[n:]),
                    sum(x == y for x, y in zip(active[:n], active[n:], strict=True)),
                    flush=True,
                )
    write("replication", fits)


if __name__ == "__main__":
    main()
