"""Check finite nonlinear inequalities and enclose both time boundaries using Arb."""

from flint import arb as R
from flint import ctx

ctx.prec = 180
pi = R.pi()
base = 1 / R(8).sqrt()
f = 8 / (3 * R(3).sqrt())
r = R("1e-5")
delta = R(".001")
s = (pi / 256).sin()
h = r * s
U = r * (pi / 256).cos()
A = delta * f
inner = A * R(".9999994")
outer = A * R("1.000001")


def box(a, b):
    return R(a).union(R(b))


def estimate_tube():
    t = R(".014")
    L = R(".0027")
    for T, d, k in [(t, R(".000162"), L), (R(".08"), R(".005"), R(".10"))]:
        assert r * (1 + T) + f * (1 + delta) * T * T / 2 < d
        assert 2 * d * (2 * base + d) / ((R(".25") + (base - d) ** 2) ** (R("2.5"))) < k
    # Uniform nominal error, with the extra displacement proportional to |p|-s.
    q = 1 - L * t * t / 2
    assert L * (h + U * t + A * t * t / 2) / q < outer - A
    assert L / q < R(".00271") and R(".00271") * t * t / 2 < 1
    assert L * h + inner < delta * (f - L * R(".000162"))
    assert f * t * t / 2 + h < R(".000162")
    # Tail of the paired history, using cubic Hermite interpolation.
    duration = R(".065")
    speed = R(".000020")
    excursion = h + duration * speed
    assert excursion < R(".0000015")
    assert 6 * h / duration**2 + 4 * speed / duration < R(".00145")
    assert f * R(".08") ** 2 / 2 + excursion < R(".005")
    assert R(".00145") + R(".10") * excursion < delta * (f - R(".10") * R(".005"))
    assert U / inner < R(".0066")
    assert R(".0066") < R(".014") and R(".014") + duration < R(".08") < 2 * pi
    # A single overlap at the noisy boundary persists until the exact merge.
    assert 1 - R(".014") ** 2 > 0
    # At t = .014 even a zero-noise projection cannot survive.
    assert h - U * t / 2 - inner * t * t / 4 + U**2 / (4 * inner) < 0
    assert margin(R(".0066"), R(".00654"), outer, R(".70") * h) > 0
    assert R(".014") * U < R("1.5") * h
    assert r + f * (1 + delta) * (R(".0110001") + R(".008747260331195893")) < R(".036")


def contact_bounds():
    t = R(".014")
    d = R(".000162")
    L = R(".0027")
    K = R(".003")
    assert (1 + delta) * L < K
    z = base + d
    a = R(".25") + (base - d) ** 2
    assert 4 * z / a ** R("2.5") + 5 * z * L / a < 30
    assert f - L * d > 1
    gain = 1 / (1 - K * t * t / 2)
    assert t * gain < R(".015")
    assert K * t * t * R(".015") / 2 < R("5e-9") and K * t * R(".015") < R("1e-6")
    assert t * f * gain < R(".022")
    assert t * R(".015") * 16 * R(".022") ** 2 < R("1e-5")
    assert R(".99") / (16 * delta) > 1
    assert h + U * t + outer * t * t / 2 < R("4.2e-7")
    assert U + outer * t < R(".000032")
    err = L * R("4.2e-7") + delta * L * d
    assert err < R("1.6e-9")
    assert err * t + 2 * A * R("5e-9") < R("4e-11")
    assert A * (R(".0066") - R(".00002")) - U - R("4e-11") > R("1.2e-7")
    assert t * R("4.2e-7") < R("6e-9")
    assert R("4.2e-7") + t * R(".000032") < R("1e-6")
    assert A - err > R(".0015")
    assert (1 + delta) * f * t * t / 2 + h < d
    assert (1 + delta) * f * R(".08") ** 2 / 2 + R(".0000015") < R(".005")


def margin(t, l, B, eps):
    return h - U * (t - l) - B * ((t - l) ** 2 + l**2) / 2 - eps * (1 + l**2).sqrt()


def optimal_value(t, B, eps):
    # F'' <= -2B. The correction bounds even an inexact choice of l.
    l = (t + U / B) / 2
    for _ in range(7):
        l = (t + (U - eps * l / (1 + l * l).sqrt()) / B) / 2
    assert 0 < l < t
    gap = margin(t, l, B, eps)
    slope = U + B * (t - 2 * l) - eps * l / (1 + l * l).sqrt()
    return gap.union(gap + slope**2 / (4 * B)), l


def root(B, eps):
    lo, hi = R(".0066"), R(".014")
    assert optimal_value(lo, B, eps)[0] > 0 and optimal_value(hi, B, eps)[0] < 0
    for _ in range(86):
        mid = (lo + hi) / 2
        score, _ = optimal_value(mid, B, eps)
        if score > 0:
            lo = mid
        elif score < 0:
            hi = mid
        else:
            break
    return lo.union(hi)


def threshold(t, l, n=8192):
    if t == 0:
        return base
    # Enclose the nominal unit projection by integrating the small force residual.
    # z_c(u) = z_* - f u^2/2 + e, 0 <= e <= 5e-7 u^2/2.
    assert t <= R(".014") and R(".0027") * R(".000162") < R("5e-7")
    dt = t / n
    out = base - f * t * (t / 2 - l)
    for k in range(n):
        u = (k * dt).union((k + 1) * dt)
        z = base - (f - box(0, "5e-7")) * u**2 / 2
        y = z**2
        # Rationalise f - |F(z)| to avoid cancellation near the maximum.
        sq = R(".25") + y
        diff = (R(64) / 27) * (y - R(".125")) ** 2 * (y + 1) / (sq**3 * (f + z / (sq * sq.sqrt())))
        out += (t - l - u) * diff * dt
    return out / (1 + l * l).sqrt()


def run():
    estimate_tube()
    contact_bounds()
    print("Force bounds", inner, outer)
    print("half-gap, quarter noise", h, h / 4)
    for ratio in ("0", ".1", ".25", ".4", ".5", ".6", ".7"):
        eps = R(ratio) * h
        lo = root(outer, eps)
        hi = root(inner, eps)
        assert lo < hi and hi - lo < R("1e-8")
        print("error fraction", ratio, lo, hi)
        if ratio == ".25":
            assert lo > R(".01149076") and hi < R(".01149077")
        if ratio == "0":
            assert lo > R(".01358479") and hi < R(".01358480")
    # Height-only comparison. Before .014 use constant relative acceleration.
    for B in (outer, inner):
        stop = ((U * U + R("1.5") * B * h).sqrt() - U) / B
        assert R(".006223005") < stop < R(".006223009")
        print("Height-only threshold", stop)
    # For all t from the inner height-only contact to .014.
    assert 2 * U * U / (3 * h) < inner
    assert 2 * R(".75") * h / R(".006223005") - U < R(".000020")
    for t, l in [(R(".01149076"), R(".008992637886729549")), (R(".011"), R(".008747260331195893"))]:
        norm = (1 + l * l).sqrt()
        extra = margin(t, l, outer, h / 4) / norm
        assert extra > R("4e-15")
        level = threshold(t, l)
        print("Time", t, "unit coefficients", 1 / norm, -l / norm)
        print("Extra clearance", extra, "threshold", level)
        reported = R(".35359654147176939") if t > R(".0114") else R(".35359485760059284")
        assert abs(level - reported) < R("1e-15")
        assert level.rad() < extra / 3


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run()
