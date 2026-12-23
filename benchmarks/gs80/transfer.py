"""The extension to straight lines may yield nonpositive extrapolations.
Keep every episode. Hand such views back to Research Loop's default acquisition.
"""

import gzip
import json
from concurrent.futures import ProcessPoolExecutor

from episodes import generate
from settings import DATA, specs


def record(t):
    r = generate(t)
    try:
        return json.dumps(r, separators=(",", ":"), allow_nan=False), False
    except ValueError:
        # Selector abstains from changing a plan if it cannot form the input.
        # No changes to outputs, actual costs, decision rule, training or weights.
        r["view"] = {"model": [], "order": r["view"]["order"], "n": r["n"]}
        r["fallback"] = "nonfinite forecast"
        return json.dumps(r, separators=(",", ":"), allow_nan=False), True


if __name__ == "__main__":
    dest = DATA / "transfer.jsonl.gz"
    staged = dest.with_suffix(".partial")
    counter = 0
    with gzip.open(staged, "wt") as out, ProcessPoolExecutor(max_workers=5) as pool:
        tasks = [("transfer", i, s) for i, s in enumerate(specs("transfer"))]
        for line, skipped in pool.map(record, tasks, chunksize=8):
            print(line, file=out)
            counter += int(skipped)
    staged.replace(dest)
    print(len(tasks), "episodes,", counter, "fallbacks")
