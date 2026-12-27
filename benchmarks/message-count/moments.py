"""Enclose both weighted integrals about the midpoint of each time strip."""

from functools import lru_cache

from flint import arb as R


@lru_cache
def moments(count):
    assert count % 2 == 0
    result = []
    for j in range(count):
        a, b = R(j) / count, R(j + 1) / count
        m = (a + b) / 2

        # Integral of x(1-x)/2 and |x-1/2|. Endpoints never straddle 1/2.
        def primitive(x, m=m, sign=(-1 if 2 * j < count else 1)):
            w = x * x / 4 - x**3 / 6
            v = sign * (x * x - x) / 2
            return (w, v, x**3 / 6 - x**4 / 8 - m * w, sign * (x**3 / 3 - x * x / 4) - m * v)

        left, c, r = map(primitive, (a, m, b))
        result.append(
            (
                a.union(b),
                m,
                r[0] - left[0],
                r[1] - left[1],
                c[2] - left[2],
                r[2] - c[2],
                c[3] - left[3],
                r[3] - c[3],
            )
        )
    return result


def integrate(e, phase, t, speed, height, velocity, acc, count):
    def terms(x, derivative):
        u = t * x
        sn, cs = (phase + u * speed).sin_cos()
        a = (1 - e * cs) / 2
        z = height + velocity * u + acc * u * u / 2
        v = velocity + acc * u
        den = a * a + z * z
        weight = 1 / (den * den * den.sqrt())
        top = 3 * z * e * sn / 4 + (2 * z * z - a * a) * v
        df = top * weight
        if not derivative:
            return df, z * den * weight
        dden = e * sn / 2 + 2 * z * v
        dtop = v * e * sn / 4 + 3 * z * e * cs / (8 * a) + 4 * z * v * v + (2 * z * z - a * a) * acc
        return (dtop - 5 * top * dden / (2 * den)) * weight, -df

    jerk = force = R(0)
    for x, m, wj, wf, jl, jr, fl, fr in moments(count):
        dj, df = terms(x, True)
        midj, midf = terms(m, False)
        # Left and right moments have opposite signs. Allow independent slopes.
        jerk += wj * midj + t * (jl * dj + jr * dj)
        force += wf * midf + t * (fl * df + fr * df)
    return jerk, force
