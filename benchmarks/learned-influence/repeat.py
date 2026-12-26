import json
from concurrent.futures import ProcessPoolExecutor

from game import ROOT
from train import run


def replicate(jobs):
    with ProcessPoolExecutor(jobs) as pool:
        return list(pool.map(run, [("gate", "two", j) for j in range(301, 311)]))


if __name__ == "__main__":
    fits = replicate(8)
    (ROOT / "data" / "repeat.json").write_text(json.dumps(fits, indent=1) + "\n")
    for r in fits:
        print(r["seed"], r["params"][0])
