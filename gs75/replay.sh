#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1 LC_ALL=C
unset PYTHONOPTIMIZE
case "$*" in
    --quick) full=0;;
    "") full=1;;
    *) echo 'Usage: bash replay.sh [--quick]' >&2; exit 2;;
esac
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sha256sum --check --quiet plan.sha256
python3 -c 'assert __debug__'
python3 certify.py "$tmp/drops.json" >"$tmp/counts.txt"
python3 models.py >"$tmp/models.txt"
python3 symmetry.py >"$tmp/orbits.txt"
for f in drops.json counts.txt models.txt orbits.txt; do cmp "data/$f" "$tmp/$f"; done
gzip -dc data/rivals.txt.gz > "$tmp/rivals"
gzip -dc data/tree.txt.gz > "$tmp/tree"
test "$(sort -u "$tmp/rivals" | wc -l)" -eq 21995
compile=("${CXX:-g++}" -std=c++20 -O3 -Wall -Wextra)
"${compile[@]}" verify.cpp -o "$tmp/verify"
"$tmp/verify" "$tmp/orbits.txt" "$tmp/rivals" "$tmp/tree" > "$tmp/verify.txt"
cmp data/verify.txt "$tmp/verify.txt"
tail -n 3 "$tmp/verify.txt"
python3 serial.py "$tmp/policy.json" >"$tmp/serial.txt"
python3 audit.py "$tmp/policy.json" "$tmp/hard.json" >"$tmp/audit.txt"
python3 build.py "$tmp" "$tmp/explore.html"
for f in serial.txt policy.json hard.json audit.txt; do cmp "data/$f" "$tmp/$f"; done
cmp explore.html "$tmp/explore.html"
cat "$tmp/audit.txt"
if ((full));then
    "${compile[@]}" search.cpp -o "$tmp/search"
    "$tmp/search" "$tmp/orbits.txt" "$tmp/lib2" "$tmp/tree2" > "$tmp/search.txt"
    cmp "$tmp/lib2" "$tmp/rivals"
    cmp "$tmp/tree2" "$tmp/tree"
    cmp "$tmp/search.txt" data/search.txt
    python3 serial.py --all >"$tmp/serial-all.txt"
    cmp data/serial-all.txt "$tmp/serial-all.txt"
    awk 'NR>1 && $1~/^[0-7]$/ {print $1,$2,$3,$4,$5,$7}' "$tmp/serial.txt" >"$tmp/short"
    awk 'NR>1 && $1~/^[0-7]$/ {print $1,$2,$3,$4,$5,$7}' "$tmp/serial-all.txt" >"$tmp/long"
    cmp "$tmp/short" "$tmp/long"
    echo 'Rebuilt the proof stream and recalculated all 46 adaptive values.'
fi
echo 'GS75 replay passed.'
