"""Recompute the exact tests and check the saved study. Python 3.12, standard library."""

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

import alignment
import contrasts
import exact
import gain
import repeats
import span

ROOT = Path(__file__).resolve().parent


def replay():
    result = dict(
        exact=exact.tables(),
        alignment=alignment.check(),
        span=span.check(),
        contrasts=contrasts.check(),
        gain=gain.check(),
        repeats=repeats.check(),
    )
    assert sum(row["masks"] for row in result["exact"]["sweep"]) == 87360
    assert result["alignment"]["three_bits"]["checked"] == 65536
    assert result["span"]["counts_by_rank"]["2"] == 408
    assert result["contrasts"]["basis_patterns"] == 1364
    print("87,360 masks, 65,536 signal/reward pairs, 19,683 decision tables,")
    print("1,364 raw patterns, rank tests, parity, repetition and two-trial checks passed.")
    return json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def check_files():
    records = (ROOT / "evidence.sha256").read_text().splitlines()
    for record in records:
        expected, name = record.split("  ", 1)
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Checksum differs for {name}")
    print(f"{len(records)} checksums match.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write", action="store_true", help="Regenerate data instead of verifying the archive"
    )
    parser.add_argument("--lean", action="store_true", help="Run the optional Lean proofs")
    parser.add_argument(
        "--paper", action="store_true", help="Compare a local build to the saved PDF byte for byte"
    )
    args = parser.parse_args()
    if not __debug__:
        parser.error("Remove -O or PYTHONOPTIMIZE so that all mathematical checks run.")
    data = ROOT / "data" / "results.json"
    if args.write:
        data.parent.mkdir(exist_ok=True)
        data.write_text(replay())
    else:
        check_files()
        if replay() != data.read_text():
            raise ValueError("Replay differs from data/results.json")
        print("Saved rational results match.")
    if args.lean:
        subprocess.run(["bash", str(ROOT / "lean" / "check.sh")], check=True)
    if args.paper:
        with tempfile.TemporaryDirectory() as out:
            copy = Path(out) / "value.pdf"
            subprocess.run(["bash", str(ROOT / "render.sh"), str(copy)], check=True)
            if copy.read_bytes() != (ROOT / "value.pdf").read_bytes():
                raise ValueError(
                    "PDF bytes differ. Compare your TeX toolchain with the reference build."
                )
            print("PDF rebuild matches.")


if __name__ == "__main__":
    main()
