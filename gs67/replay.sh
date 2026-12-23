#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
case "$*" in
    --quick) mode=quick;;
    --rank) mode=rank;;
    "") mode=full;;
    *) echo "Usage: bash replay.sh [--quick | --rank]" >&2; exit 2;;
esac
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sha256sum -c plan.sha256
if [[ "$mode" == full ]]; then
    g++ -O3 -std=c++20 scan.cpp -o "$tmp/scan"
    "$tmp/scan" "$tmp/scan.txt"
    cmp "$tmp/scan.txt" data/scan.txt
    g++ -O3 -std=c++20 direct.cpp -o "$tmp/direct"
    python3 eight.py --feed | "$tmp/direct" >"$tmp/direct.txt"
    cmp "$tmp/direct.txt" data/direct.txt
    echo 'All 18 primes and 384 recurrences per prime checked directly.'
fi
for test in eight levels; do
    python3 "$test.py" | tee "$tmp/$test.txt"
    cmp "$tmp/$test.txt" "data/$test.txt"
done
python3 build.py "$tmp/demo.html"
cmp "$tmp/demo.html" explore.html
if [[ "$mode" != quick ]]; then
    if [[ "$mode" == full ]]; then
        python3 -u measured.py --full | tee "$tmp/observed.txt"
        cmp "$tmp/observed.txt" data/observed.txt
    else
        python3 -u measured.py | tee "$tmp/observed.txt"
        head -n -2 data/observed.txt >"$tmp/expected"
        cmp "$tmp/observed.txt" "$tmp/expected"
    fi
fi
echo 'GS67 checks passed.'
