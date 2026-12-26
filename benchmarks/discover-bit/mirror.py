"""Verify a pair of time-reflected orbital phases with the same available target data."""

import argparse
from pathlib import Path

from source import PREVIOUS

# Imports from the preceding proof. Keep them below the path setup.
# isort: split
import eccentric
import landing
from bounds import R

HERE = Path(__file__).resolve().parent


def coefficients():
    # Optional search only. Verification works on the fixed decimal coefficients.
    from math import pi

    import numpy as np
    from fit import fit

    data, entry = fit(pi - 3.149)
    np.savetxt(HERE / "mirror" / "fit.csv", data, delimiter=",", fmt="%.16g")
    np.savetxt(HERE / "mirror" / "start.csv", entry, delimiter=",", fmt="%.17g")


def check(steps=32, order=18):
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    assert Path(landing.__file__).resolve().parent == PREVIOUS
    eccentric.tube()
    xi = R.pi() - R("3.149")
    # The phases sum to exactly 2 pi. The perturbation histories up to the reading
    # use the prescribed correction switches, followed by eta = 0 up to entry.
    for sign, base in [(1, "1.212"), (-1, "5.086")]:
        phase = R(base) + xi
        val = eccentric.enclose(eccentric.E, phase, 128, sign, R(".0095"), True)[0]
        # val is the signed excess after the full adverse sensor error.
        assert R("-.5") < val < 0
        print("phase", phase.str(12), "signed excess / h", val.str(9))
    landing.DATA = HERE / "mirror"
    landing.CENTRE = xi
    landing.RAD = R(0)
    landing.BOX = R(".00019")
    landing.STEPS = steps
    landing.ORDER = order
    return landing.check()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refit", action="store_true")
    parser.add_argument("--fine", action="store_true")
    args = parser.parse_args()
    if args.refit:
        coefficients()
    check(48, 16) if args.fine else check()
