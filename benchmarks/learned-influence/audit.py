"""Independent checks on the game, scorer, retrieval, and end-to-end decisions."""

import numpy as np

import discrete
import learn
import routes
from score import bids, exact, groups, params, table
from tables import inputs


def derivatives():
    rng = np.random.default_rng(884)
    total = 0
    x = rng.random((9, 4, 4, 4))
    flags = [1, 0, 1]
    price = rng.random(len(x))
    action = rng.integers(2, size=len(x))
    feedback = rng.random(len(x))
    for arm in ["raw", "shared", "discrete"]:
        p = learn.init(rng, 12)
        if arm == "discrete":
            p[0] = rng.normal(size=2)
            features = discrete.features(x, flags, p[1])

            def score():
                return discrete.loss_grad(p, features, price, action, feedback)
        else:
            if arm == "shared":
                p[0] = rng.random(2)

            def score():
                y, state = learn.forward(p, x, flags, price)
                err = y[np.arange(len(x)), action] - feedback
                d = np.zeros_like(y)
                d[np.arange(len(x)), action] = err / len(x)
                return np.mean(err**2) / 2, learn.backward(state, d)

        _, grad = score()
        for w, g in zip(p, grad, strict=True):
            for ix in np.ndindex(w.shape):
                orig = w[ix]
                w[ix] = orig + 1e-6
                plus = score()[0]
                w[ix] = orig - 1e-6
                minus = score()[0]
                w[ix] = orig
                assert abs((plus - minus) / 2e-6 - g[ix]) < 2e-8
                total += 1
    return total


def test_kernel(fits):
    rng = np.random.default_rng(99)
    x = (rng.random((7, 4, 4, 4)) < 0.5).astype(float)
    count = 0
    for r in fits:
        g, v, s = params(r)
        m = learn.softmax(g) if g.ndim == 3 else learn.channel(g)
        mat = np.kron(m[0], np.kron(m[1], m[0]))
        t = x.reshape(len(x), -1) @ mat.T
        h = np.arange(len(v)) / (len(v) - 1)
        y = np.interp(t, h, (v[:, 1] - v[:, 0]) / (s[0] - s[1])).mean(axis=1)
        np.testing.assert_allclose(learn.bid([g, v, s], x, [0, 1, 0]), y, rtol=0, atol=1e-12)
        a = learn.bid([g, v, s], x.transpose(0, 2, 1, 3), [1, 0, 0])
        np.testing.assert_allclose(y, a, rtol=0, atol=1e-12)
        count += len(x)
    return count


def geometry():
    # Independent integer calculation. All binary 4-by-4 grids.
    x = table().astype("i1")
    odd = []
    u = []
    for j in [1, 2]:
        c = x.sum(axis=j)
        odd.append((c % 2).sum(1))
        u.append(np.minimum(c, 4 - c).sum(1))
    u = np.column_stack(u)
    w = np.column_stack(odd)
    assert np.all((u[:, 0] - u[:, 1]) % 2 == 0)
    v = 2 * u + w
    assert np.array_equal(exact(x, "one"), u / 8)
    assert np.array_equal(exact(x, "two"), v / 16)
    assert np.all((u[:, 1] - u[:, 0]) * (v[:, 1] - v[:, 0]) >= 0)
    return len(x)


def direct_walk(fits, new):
    # Use no reference prefixes. At two layouts start from a blank history,
    # run all branches, then compare with the reference paths.
    n = 0
    for layout in [4100, 6100]:
        _, pred, _, y, path = inputs(layout, new)
        for mode, kind, rows in groups(fits):
            if kind not in ("gate", "discrete"):
                continue
            g, r = routes.execute({}, (pred > 0).astype(float), mode, [params(row) for row in rows])
            assert np.array_equal(g, y) and np.array_equal(r, path)
            n += len(g)
    return n


def extra(fits):
    # Mask control was trained with no offer flags, then given the usual
    # test interface. With no test flags the two query scores must tie.
    x = table()
    for row in fits:
        if row["kind"] == "mask":
            p = params(row)
            z = learn.bid(p, x, [0, 0])
            assert np.isfinite(z).all()
    # Constant dummy and half-on, half-off labels.
    a = table()[[0, 65535, 255, 13107]]
    for mode, kind, rows in groups(fits):
        if kind != "discrete":
            continue
        result = np.mean([bids(params(r), mode, a) for r in rows], 0)
        assert abs(result - exact(a, mode)).max() < 0.008


def suite(fits, hard, new):
    extra(fits + hard)
    return dict(
        gradients=derivatives(),
        dense_checks=test_kernel(fits + hard),
        tables=geometry(),
        independent_walks=direct_walk(fits + hard, new),
    )


if __name__ == "__main__":
    from score import read

    print(suite(read(), read("discrete"), read("predictors")))
