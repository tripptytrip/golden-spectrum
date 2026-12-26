"""Embed the worked policy and held-out scores in an offline page."""

import json

from train import ROOT


def build():
    def load(name):
        return json.loads((ROOT / "data" / f"{name}.json").read_text())

    compact = {}
    for row in load("scores"):
        if row["family"] == "route" and row["depth"]:
            p = row["policies"]
            compact[str(row["n"]) + "/" + str(row["depth"])] = [
                row["labels_per_layout"],
                p["fit"]["root"],
                p["fit"]["accuracy"],
                p["initial"]["accuracy"],
                p["empirical"]["accuracy"],
            ]
    comparison = []
    for row in load("follow"):
        if row["family"] == "equal" and row["depth"] == 2048:
            for key in ("fit", "fit_hard", "zero_hard", "empirical"):
                v = row["policies"][key]
                comparison.append([v["root"], v["accuracy"]])
    data = dict(weights=load("fit-201")["weights"], scores=compact, comparison=comparison)
    return (
        (ROOT / "viewer.in.html")
        .read_text()
        .replace("__EVIDENCE__", json.dumps(data, separators=(",", ":")))
    )


if __name__ == "__main__":
    (ROOT / "explore.html").write_text(build())
