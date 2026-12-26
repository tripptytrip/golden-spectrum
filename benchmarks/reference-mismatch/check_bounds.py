"""Enclose the scalar constants in theorem.md with Arb real ball arithmetic."""

import itertools

from flint import arb as R
from flint import ctx

ctx.prec = 160
pi = R.pi()
w = R(8).sqrt()
A = 2 * pi * w
C, S = A.cos(), A.sin()
g_inf = 5 + 1 / w
I = A / 2 - (2 * A).sin() / 4
J = S**4 / 2
K = S**2 / 2
L = A / 4 - (4 * A).sin() / 16


def norm(a, b):
    # Norm of (a,b) V^{-1}.
    return ((a * C + b * S) ** 2 + ((b * C - a * S) / w) ** 2).sqrt()


def physical(x, y):
    return ((C * x + S * y) ** 2 + 8 * (C * y - S * x) ** 2).sqrt()


def moments(b):
    # F = sign(sin(q)*(sin(q)-b*cos(q))). The negative intervals all have length h.
    h = b.atan()
    return (
        I - 6 * (h - (2 * h).sin() / 2),
        K - 6 * h.sin() ** 2,
        A - I - 6 * (h + (2 * h).sin() / 2),
    )


def leading(b):
    i, k, _ = moments(b)
    h = norm(1, b)
    n = norm(1, 0)
    integral = i - b * k
    dot = (C + b * S) * S + (b * C - S) * C / 8
    derivative_sign = (2 * n - h) * k - integral * dot / h
    return derivative_sign, (1 - h / (2 * n)) / (g_inf * integral)


def find_limit():
    a, b = R(".43"), R(".44")
    assert leading(a)[0] > 0 and leading(b)[0] < 0
    for _ in range(80):
        m = (a + b) / 2
        v = leading(m)[0]
        if v > 0:
            a = m
        elif v < 0:
            b = m
        else:
            break
    box = a.union(b)
    d = leading(box)[1]
    assert R(".0134157658778307") < d < R(".0134157658778309")
    print("Limiting tilt and mismatch coefficient", box, d)
    return d


def integral_bounds(b):
    h = b.atan()
    knots = [R(0)]
    for j in range(6):
        knots.extend([j * pi + h, (j + R(".5")) * pi])
        if j < 5:
            knots.append((j + 1) * pi)
    knots.append(A)
    # Subdivide where sin, cos or f change sign. Integrate exactly on each interval.
    cs = sn = H = G = M = N = R(0)
    for a, t in itertools.pairwise(knots):
        assert t > a
        mid = (a + t) / 2

        def sign(x):
            assert x > 0 or x < 0
            return 1 if x > 0 else -1

        c = sign(mid.cos())
        s = sign(mid.sin())
        f = sign(mid.sin() - b * mid.cos())
        sin = a.cos() - t.cos()
        cos = t.sin() - a.sin()
        sc = (t.sin() ** 2 - a.sin() ** 2) / 2
        ss = (t - a) / 2 - ((2 * t).sin() - (2 * a).sin()) / 4
        cc = (t - a) - ss
        d = f * (sin - b * cos)
        dcos = f * (sc - b * cc)
        dsin = f * (ss - b * sc)
        H += c * dcos
        G += s * dsin
        M += cs * d + c * (dsin - a.sin() * d)
        N += sn * d + s * (a.cos() * d - dcos)
        cs += c * cos
        sn += s * sin
    print("Absolute integrals H, G, M, N", H, G, M, N)
    assert H < R("6.339") and G < R("9.071") and M < 71 and N < 71
    # The two nontrivial vertices for the absolute response of the reference.
    # The edges with g=0 are bounded by H*s.
    a = R(".01228")
    g = R("5.354")
    theta = (a / g).atan()
    cuts = [R(0), h]
    for j in range(1, 6):
        cuts.extend([j * pi - theta, j * pi + h])
    cuts.append(A)
    val = R(0)
    for x, y in itertools.pairwise(cuts):
        assert x < y
        ss = (y - x) / 2 - ((2 * y).sin() - (2 * x).sin()) / 4
        sc = (y.sin() ** 2 - x.sin() ** 2) / 2
        val += abs((g + a * b) * ss + (a - g * b) * sc - a * b * (y - x))
    assert val < g * R("9.071")
    print("Reference at outer vertex", val)


def lower():
    b = R(".43")
    integral_bounds(b)
    s = R(".01228")
    delta = R(".001")
    assert (pi / 256).sin() < s
    assert g_inf < R("5.35356") and 5 + (pi / 256).cos() / w > R("5.35350")
    assert norm(1, b) < R(".39482") and norm(1, 0) > R(".56641")
    assert ((1 + s) ** 2 + R(".708") ** 2).sqrt() + R(".254") < R("1.5")
    mu = R(".00100004")
    assert delta + 6 * (7 * delta / 100) ** 2 < mu
    # 1.5 times the spatial slope in scaled coordinates divided by s.
    assert R("1.5") * (R(".01") / 100 + R("1.001") * 84 * delta / 10000) / 12 < R(".000014")
    E = R("1.019")
    assert (18 * mu).exp() < E
    p = mu * (R("6.339") + mu * E * 71)
    q = mu * (R("9.071") + mu * E * 71)
    mismatch = R(".013054") * (R("5.354") * R("9.071") + mu * E * (1 + E) * 71 * (s + R("5.354")))
    noise = R(".39482") * (1 / R(".56641") + R(".001")) / 2
    print("Boundary coefficients", p, q, mismatch, noise)
    assert p < R(".00642") and q < R(".00915") and mismatch < R(".6443") and noise < R(".3488")
    assert R(".00642") + R(".6443") + R(".3488") < 1
    assert (R(".30") + s) / (w * ((1 - R(".30") ** 2).sqrt() + (pi / 256).cos())) < R(".06")
    assert (s / norm(1, 0) + R(".000012")) / 4 < R(".006")
    assert R(".15") + R(".127") + R(".006") < R(".30")
    assert (1 - R(".30") ** 2).sqrt() / w > R(".133")


def upper():
    G = R("5.35350").union(R("5.35356"))
    d = R(".01344")
    i, k, c = moments(R(".43"))
    a = L / (2 * G * (I * L - J * K))
    b = -K / (2 * G * (I * L - J * K))
    s = R(".01228")
    assert a + abs(b) + d / 2 < R(".0181")
    x = (1 - G * d * i) / 2
    y = G * d * k / 2
    u = -(a * K + b * L - d * k / 2)
    v = a * (A - I) + b * (1 - C**4) / 2 - d * c / 2
    norms = (physical(x, y), physical(-x + s * u, -y + s * v))
    print("Upper construction, linear half distances per s", *norms)
    assert max(norms) < R(".440")
    scale = R(1200)
    assert 6 * 7**3 * R("1.001") / scale**2 < R(".001432")
    assert 1 + 18 * (R(".0181") * 7 + R(".001432") * s) < R("3.3")
    assert 18 * (R(".0181") * R("3.3") + R(".001432")) < R("1.102")
    assert (18 * 49 * R("3.3") + R(".0181") * 6 * 343) / scale**2 < R(".0021")
    assert 3 * 18 * (R(".0181") * R("1.102") + R(".0021")) * s**2 < R(".00019")
    assert 1 / (4 * norm(1, 0)) - R(".00025") > R(".4411")
    print("256-label bracket (ppm)", *(10**6 * (pi / 256).sin() * x for x in [R(".01304"), d]))


if __name__ == "__main__":
    lower()
    upper()
    find_limit()
