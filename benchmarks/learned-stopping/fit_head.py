import json

from product import solve, train_head
from protocol import ROOT, configure


def learn():
    _, log, _, _ = configure("short", 1300)
    x, g, c = log
    w, loss = solve(log, 1300)
    p, trace = train_head(x, g * (2 * c - 1), w)
    return dict(layout=1300, loss=loss, weights=p.tolist(), trace=trace)


if __name__ == "__main__":
    h = learn()
    (ROOT / "data" / "head.json").write_text(json.dumps(h, indent=1) + "\n")
    print(h["weights"], h["trace"][-1])
