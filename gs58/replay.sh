#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sha256sum --check plan.sha256
mkdir "$tmp/data"
opts=(-std=c++20 -O3 -Wall -Wextra -Werror -fsanitize=signed-integer-overflow -fno-sanitize-recover=all)
case "$*" in
    --quick)
        cp data/{factors,patterns,five}.txt "$tmp/data/"
        ;;
    "")
        g++ "${opts[@]}" scan.cpp -o "$tmp/scan"
        "$tmp/scan" "$tmp/data" >"$tmp/data/factors.txt"
        ;;
    *) echo 'Usage: bash replay.sh [--quick]' >&2;exit 2 ;;
esac
python3 analyse.py "$tmp/data" | tee "$tmp/data/summary.txt"
python3 law.py > "$tmp/data/law.txt"
python3 example.py | tee "$tmp/data/example.txt"
python3 witnesses.py "$tmp/data" "$tmp/witness" > "$tmp/data/direct.txt"
if [[ "$*" == --quick ]]; then
    head -2 data/direct.txt >"$tmp/expected"
    diff -u "$tmp/expected" "$tmp/data/direct.txt"
    rm "$tmp/data/direct.txt"
    for file in "$tmp/data/"*; do diff -u "data/$(basename "$file")" "$file"; done
    echo 'GS58 quick replay passed on saved observations.'
else
    g++ "${opts[@]}" check.cpp -o "$tmp/check"
    for book in A B C D; do
        python3 starts.py "$book" >"$tmp/initial"
        "$tmp/check" "$book" "$tmp/initial" <"$tmp/witness" >>"$tmp/data/direct.txt"
    done
    cat "$tmp/data/direct.txt"
    diff -ru data "$tmp/data"
    echo 'GS58 fresh scan and recurrence checks passed.'
fi
