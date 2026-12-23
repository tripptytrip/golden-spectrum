#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
case "$*" in
  --quick) full=0;;
  "") full=1;;
  *) echo "Usage: bash replay.sh [--quick]" >&2;exit 2;;
esac
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sha256sum --check plan.sha256
if (( full ));then
    python3 generate.py "$tmp"
    cmp data/grids.txt "$tmp/grids.txt"
    cmp data/truth.jsonl "$tmp/truth.jsonl"
fi
python3 recover.py data/bits.txt "$tmp/census.jsonl"
python3 recover.py data/grids.txt "$tmp/predicted.jsonl"
cmp data/predicted.jsonl "$tmp/predicted.jsonl"
python3 operations.py data/grids.txt > "$tmp/operations.jsonl"
cmp data/operations.jsonl "$tmp/operations.jsonl"
python3 check.py "$tmp/census.jsonl" "$tmp/predicted.jsonl" > "$tmp/results.txt"
cmp data/results.txt "$tmp/results.txt"
head -1 "$tmp/results.txt"
tail -1 "$tmp/results.txt"
python3 paired.py "$tmp/predicted.jsonl" > "$tmp/paired.txt"
cmp data/paired.txt "$tmp/paired.txt"
if (( full ));then
    python3 repair.py --full > "$tmp/repair.txt"
    cmp data/repair.txt "$tmp/repair.txt"
    cat "$tmp/repair.txt"
    python3 stress.py > "$tmp/stress.txt"
    cmp data/stress.txt "$tmp/stress.txt"
    cat "$tmp/stress.txt"
else
    python3 repair.py > "$tmp/repair.txt"
    head -3 "$tmp/repair.txt" > "$tmp/have"
    head -3 data/repair.txt > "$tmp/want"
    cmp "$tmp/have" "$tmp/want"
fi
python3 build.py "$tmp/view"
cmp explore.html "$tmp/view"
echo 'GS74 checks passed.'
