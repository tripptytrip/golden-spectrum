"""A three-way obstruction for the projected reading with a preselected orbital message."""

from itertools import combinations

from source import PREVIOUS

# Imports from the preceding proof. Keep them below the path setup.
# isort: split
from eccentric import E, R, enclose, tube


def verify():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    assert PREVIOUS.is_dir()
    tube()
    spans = [
        (".009529", ".009531", 256),
        (".009531", ".00955", 64),
        (".00955", ".0098", 32),
        (".0098", ".011491", 16),
    ]
    left = ".009529"
    for a, b, steps in spans:
        assert a == left
        left = b
        t = R(a).union(R(b))
        intervals = []
        for angle in ("1.215", ".0047", "-1.200"):
            plus, minus = [enclose(E, R(angle), steps, s, t, True)[0] for s in (1, -1)]
            intervals.append((plus, -minus))
        for i, j in combinations(range(3), 2):
            gap = intervals[j][1] - intervals[i][0]
            print(a, b, i, j, float(gap.lower()), float(gap.upper()))
            assert 0 < gap < 1
    assert left == ".011491"


if __name__ == "__main__":
    verify()
