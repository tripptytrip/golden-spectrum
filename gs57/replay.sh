#!/usr/bin/env bash
# Rebuild in a temporary directory and compare against the archived data.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sha256sum --check plan.sha256
opts=(-std=c++20 -O3 -Wall -Wextra -Werror -fsanitize=signed-integer-overflow -fno-sanitize-recover=all)
mkdir "$tmp/data"
case "$*" in
    --quick|--summary)
        cp data/{catalogues.txt,words.csv,four.txt} "$tmp/data/"
        ;;
    "")
        g++ "${opts[@]}" census.cpp -o "$tmp/census"
        "$tmp/census" "$tmp/data" > "$tmp/data/catalogues.txt"
        ;;
    *) echo 'Usage: bash replay.sh [--quick | --summary]' >&2; exit 2 ;;
esac
python3 summarise.py "$tmp/data" "$tmp/witnesses" | tee "$tmp/data/summary.txt"
if [[ "$*" == --summary ]]; then
    diff -u data/summary.txt "$tmp/data/summary.txt"
    echo "GS57 support and frequency summaries match."
    exit 0
fi
g++ "${opts[@]}" check.cpp -o "$tmp/check"
for d in 5 6 7 8; do
    python3 starts.py "$d" > "$tmp/init"
    "$tmp/check" "$d" "$tmp/init" < "$tmp/witnesses"
done | tee "$tmp/data/direct.txt"
python3 example.py | tee "$tmp/data/example.txt"
diff -ru data "$tmp/data"
echo "All outputs match."
