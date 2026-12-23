#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
sha256sum -c plan.sha256
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
dir="$tmp/data"
mkdir "$dir"
case "$*" in
  --quick)
    cp data/{primes*.txt,single.txt,first.txt,escapes.txt,extra*.json} "$dir"
    ;;
  "")
    opts=(-O3 -std=c++20 -Wall -Wextra -Werror -fsanitize=signed-integer-overflow -fno-sanitize-recover=all)
    for src in collect single; do g++ "${opts[@]}" "$src.cpp" -o "$tmp/$src"; done
    "$tmp/collect" "$dir" | tee "$dir/cutoffs.txt"
    "$tmp/single" "$dir" | tee "$dir/census.txt"
    ;;
  *) echo 'Usage: bash replay.sh [--quick]' >&2;exit 2;;
esac
python3 hide.py "$dir"
for d in 5 9 41 401; do python3 recover.py "$dir/blind$d.json" "$tmp/out$d";done
python3 score.py "$dir" "$tmp" | tee "$dir/score.txt"
python3 counts.py "$dir" > "$dir/statistics.txt"
python3 survey.py "$dir" | tee "$dir/survey.txt"
if [[ "$*" == --quick ]]; then
  python3 extra.py "$dir" | tee "$tmp/extra"
  grep 'panel' data/extra.txt > "$tmp/saved"
  diff -u "$tmp/saved" "$tmp/extra"
  for f in "$dir/"*; do diff -q "data/$(basename "$f")" "$f"; done
else
  python3 direct.py "$dir" | tee "$dir/direct.txt"
  python3 extra.py "$dir" --full | tee "$dir/extra.txt"
  diff -qr data "$dir"
fi
echo 'GS59 replay passed.'
