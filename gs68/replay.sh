#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
case "$*" in
    --quick) mode=quick;;
    --decode) mode=decode;;
    "") mode=full;;
    --search) mode=search;;
    *) echo "Usage: bash replay.sh [--quick | --decode | --search]" >&2; exit 2;;
esac
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sha256sum --check plan.sha256
if [[ "$mode" == search ]]; then
    g++ -O3 -std=c++20 find.cpp -o "$tmp/find"
    "$tmp/find" >"$tmp/factors.txt"
    cmp inputs/factors.txt "$tmp/factors.txt"
    echo 'The targeted factor search reproduced all 18 rows.'
fi
args=()
if [[ "$mode" == full || "$mode" == search ]]; then
    python3 collect.py "$tmp/answers.txt" >"$tmp/log"
    cmp "$tmp/answers.txt" data/answers.txt
    echo 'All 23 recurrence responses on 16,384 groups agree.'
    args+=(--full)
    cp data/large.txt "$tmp/want"
else
    tail -n +2 data/large.txt >"$tmp/want"
fi
python3 six.py | tee "$tmp/six.txt"
cmp "$tmp/six.txt" data/six.txt
python3 -u large.py "${args[@]}" | tee "$tmp/large.txt"
cmp "$tmp/large.txt" "$tmp/want"
python3 build.py "$tmp/explore.html"
cmp "$tmp/explore.html" explore.html
if [[ "$mode" != quick ]]; then
    g++ -std=c++20 -O3 prefix.cpp -o "$tmp/prefix"
    python3 -u long.py "$tmp/prefix" --export "$tmp/quartets.json" "${args[@]}" | tee "$tmp/long.txt"
    cmp "$tmp/quartets.json" data/quartets.json
    if [[ "$mode" == decode ]]; then
        head -n -1 data/long.txt >"$tmp/want"
    else
        cp data/long.txt "$tmp/want"
    fi
    cmp "$tmp/long.txt" "$tmp/want"
fi
echo 'GS68 checks passed.'
