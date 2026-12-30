#!/usr/bin/env bash
# Run from a copy of GS15 adjacent to GS14, or the unpacked archive.
set -euo pipefail
cd -- "$(dirname -- "$0")"
src=$PWD
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
mkdir "$work"/{gs14,gs15}
cp ../gs14/{families.py,catalog.csv} "$work/gs14/"
cp ./*.py ./*.cjs engine.js repair.in.html "$work/gs15/"
cd "$work/gs15"
python3 -B verify.py > checks.txt
python3 -B extension.py > extension.txt
cmp extension.txt "$src/extension.txt"
for f in checks.txt trials.csv distances.csv beyond.csv questions.csv panels.csv catalogue.csv; do cmp "$f" "$src/$f"; done
echo 'Independent recurrence checks, distances and corruption tables reproduced.'
python3 -B build.py
cmp repair.html "$src/repair.html"
echo 'Standalone page reproduced.'
for arg in "$@"; do
    case "$arg" in
      --search) python3 -B search.py > search.txt; cmp search.txt "$src/search.txt"; cat search.txt;;
      --engine) node exhaustive.cjs > engine.txt; cmp engine.txt "$src/engine.txt"; tail -1 engine.txt;;
      --browser) python3 -B ui_test.py > browser.txt; cmp browser.txt "$src/browser.txt"; cat browser.txt;;
      *) echo "Unknown option $arg" >&2;exit 1;;
    esac
done
