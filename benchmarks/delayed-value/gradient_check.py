"""Check the derivative on a fixed trajectory without updating the policy."""

import numpy as np

from policy import action, gradient, hidden, init, scores, softmax
from tasks import calibrate, layouts


def check():
    rng = np.random.default_rng(105)
    errs = []
    for n in (3, 4, 5):
        w = init(rng)
        t, _ = layouts(rng, 18, n, "route")
        x = calibrate(rng, t, 8)
        h = hidden(x, w)
        path = action(rng, h, w)
        credit = rng.choice([-1, 1], size=len(t))
        g = gradient(x, h, w, path, credit)

        def score(w):
            idx, i, a, j, _ = path
            first, second, _, _ = scores(hidden(x, w), w)
            return (
                credit
                * (np.log(softmax(first)[idx, i]) + np.log(softmax(second[idx, i, a])[idx, j]))
            ).mean()

        for ix in np.ndindex(*w.shape):
            eps = np.zeros_like(w)
            eps[ix] = 1e-6
            errs.append(abs(g[ix] - (score(w + eps) - score(w - eps)) / 2e-6))
    assert max(errs) < 1e-7
    print(len(errs), "gradient comparisons. Max absolute error", max(errs))


if __name__ == "__main__":
    check()
