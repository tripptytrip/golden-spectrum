"""Embed the actually trained networks and the witness. No external runtime."""

import argparse
import json

from score import ROOT, read


def build():
    fits = read("discrete")
    data = dict(
        models={m: [r["params"] for r in fits if r["mode"] == m] for m in ("one", "two")},
        witness=read("certificate")["reversal"]["slices"],
    )
    return (
        (ROOT / "viewer.html.in")
        .read_text()
        .replace("@@MODEL@@", json.dumps(data, separators=(",", ":")))
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    if cli.parse_args().check:
        assert build() == (ROOT / "explore.html").read_text()
        print("Fitted weights match the viewer.")
    else:
        (ROOT / "explore.html").write_text(build())
