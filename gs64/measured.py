"""Optional prime experiment. Reuse the 402 GS62 testing primes.
Decode the union of groups without panel labels. Check every recovered sign.
"""

from pathlib import Path
from hashlib import sha256
import sys
from design import construction, lower
from observe import hidden, verify
from recover import axes


def columns(rows):
    # Set a common row to +1, then choose the lighter of each pair of opposite rows.
    normalized = [
        x if x.bit_count() <= 200 else x ^ (2**401 - 1)
        for x in (r ^ rows[0] for r in rows)
    ]
    return {int("".join(t), 2) for t in zip(*(format(x, "0401b") for x in normalized))}


def run(recurrences, paths=False):
    root = Path("inputs")
    if paths:
        from path import check, frame

        top = frame(130)[0]
        groups = check(130)
        extra = groups - set(top)
    else:
        top = [0] + construction(root, 833)[:396]
        extra = set()
        for i in range(9):
            for line in (root / f"panel{i}.txt").read_text().splitlines():
                extra.update(lower([int(c, 16) for c in line]))
        groups = set(top) | extra
    table, _, original, perms, qs = hidden(root, 401, [list(groups)])
    answers = table["answers"]
    print("Fixed groups", len(top), "different added groups", len(extra))
    print("Testing primes", len(answers), "observed groups", len(original))
    print(
        "SHA256 of concatenated masked answers",
        sha256("".join(answers).encode("ascii")).hexdigest(),
    )
    masks, n, _ = axes(dict(answers=answers, reference=table["reference"]))
    assert n == 401 and len(masks) == len(original)
    got = columns(masks)
    assert len(got) == 401 and got == columns(original)
    print("Matched all 401 sign columns up to row and column sign and column order.")
    if recurrences:
        verify(root, 401, table, original, perms, qs)


if __name__ == "__main__":
    run("--full" in sys.argv, "--paths" in sys.argv)
