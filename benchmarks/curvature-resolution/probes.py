"""A four-corner comparison and two first-order refinements."""

import numpy as np


def det(x, y):
    return x[0] * y[1] - x[1] * y[0]


def square(z, angle, number):
    n = len(z)
    k = round(angle)
    h = n // 4
    which = k + np.array([[-1, 1], [-3, 3]]) * (n // 8)
    p = z[which % n]
    delta = p[:, 1] - p[:, 0]
    mid = p.mean(1)
    axis = mid[1] - mid[0]
    err = np.array([det(t, axis) for t in delta])
    if number == 4:
        return int(err[0] * err[1] < 0), -1
    if number == 8:
        v = z[(which + 1) % n] - p
    else:
        assert number == 12
        v = (z[(which + 1) % n] - z[(which - 1) % n]) * 0.5
    slope = v[:, 1] - v[:, 0]
    change = v.mean(1)
    jac = np.diag([det(t, axis) for t in slope]) + np.array(
        [[det(t, -change[0]), det(t, change[1])] for t in delta]
    )
    try:
        answer = k + np.linalg.solve(jac, -err)
    except np.linalg.LinAlgError:
        return -1, -1
    cells = np.floor(answer)
    if cells[0] != cells[1]:
        return 0, -1
    # A continuous midpoint in (i,i+1) selects the half-integer i+1/2.
    return 1, int((cells[0] + 1 - h // 2) % h)
