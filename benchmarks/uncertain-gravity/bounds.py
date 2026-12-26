"""Rational checks on the numerical inequalities in theorem.md. No ODE solver."""

from fractions import Fraction as Q

d = Q(1, 1000)
r = d / 100
b = 7 * r
# Elementary bounds on pi and sqrt(8), using a deliberately loose enclosure.
assert Q("2.82") ** 2 < 8 < Q("2.83") ** 2
assert 17 < 2 * Q("3.14") * Q("2.82") < 2 * Q(22, 7) * Q("2.83") < 18
assert 1 < 8 * Q(".354") ** 2
assert Q(22, 7) / 256 < Q("0.013")
# For N=256, sin(pi/N) is between 0.012 and 0.013. For larger N
# the choice sin(pi/N)/12.5 is always at most 0.001.
assert Q("3.14") / 256 - (Q(22, 7) / 256) ** 3 / 6 > 12 * d
assert Q(22, 7) / 256 < Q("12.5") * d
assert 3 * 13 * d < (1 - Q(".013") ** 2 / 2) / 3
# These ratios increase with the radius bound and delta.
assert b * (6 * (1 + d) * b * b + Q(".01") * b) / (d * r) < Q(".006")
assert 18 * Q("7.006") * d < Q(".127")
assert 3 * 18 * 6 * b**3 / (d * r) < Q(".012")
# exp(x) <= 1/(1-x) for 0 <= x < 1.
assert 1 / (1 - 18 * d) < Q("1.02")
assert 18 * Q(".012") * d + Q(".354") < Q(".355")
assert 12 * (Q("1.02") * (26 * d + Q(".355")) + Q(".012")) < Q("4.808")
assert 6 - Q("4.808") - Q(".006") > 1
assert 18 * (Q(".127") + Q(".006")) < Q("2.4")
assert 12 - Q("2.4") - 3 * Q(".4") > 0
assert (13 + Q("2.4") + 3 * Q(".4")) / (5 * Q("8.25")) < Q(".6")
assert (Q("2.4") + 3 * Q(".6")) / 20 < Q(".4")
assert 18 * (1 + d) * b * b < Q("1e-7")
assert 6 * b**3 < Q("1e-6") * r
assert 126 / (1 - 18 * (d + Q("1e-7"))) < 129
assert 36 * (Q(".127") + 129 * d + 129 * Q("1e-7") + Q("1e-6")) < Q("9.3")
assert (Q("9.3") + 3) / 20 < Q(".62")
print("All numerical bounds in the continuous example pass.")
