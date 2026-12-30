#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
here=$PWD
out=$(mktemp -d)
trap 'rm -rf -- "$out"' EXIT
cp ./*.py owners.csv decoder.in.html "$out/"
cd "$out"
if [[ ${1:-} == --counts ]]; then
    mkdir inputs
    src="$here/inputs"
    cp "$src/primes.cpp" "$src/counts.csv" inputs/
    python3 -B coverage.py
    cmp owners.csv "$here/owners.csv"
fi
python3 -B discover.py
python3 -B verify.py >checks.txt
cmp checks.txt "$here/checks.txt"
cmp catalog.csv "$here/catalog.csv"
python3 -B build.py
cmp decoder.html "$here/decoder.html"
echo 'All catalogue, test and offline decoder files matched.'
