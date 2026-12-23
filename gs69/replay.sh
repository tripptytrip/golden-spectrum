#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
case "$*" in
    --quick) mode=quick;;
    --decode) mode=decode;;
    "") mode=full;;
    *) echo "Usage: bash replay.sh [--quick | --decode]" >&2; exit 2;;
esac
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sha256sum --check plan.sha256
if [[ "$mode" != quick ]]; then
    g++ -O3 -std=c++20 prefix.cpp -o "$tmp/prefix"
    # Only the anonymous input, the decoder and the pair screen go into this directory.
    mkdir "$tmp/blind"
    cp inputs/anonymous.json relations.py decode.py prefix.cpp "$tmp/blind/"
    (
        cd "$tmp/blind"
        python3 -u decode.py anonymous.json ../prefix answer.json
    ) | tee "$tmp/report"
    cmp "$tmp/report" data/report.txt
    cmp "$tmp/blind/answer.json" data/decoded.json
fi
if [[ "$mode" == full ]]; then
    python3 -u checks.py "$tmp/prefix" | tee "$tmp/checks"
    cmp data/checks.txt "$tmp/checks"
else
    python3 checks.py | tee "$tmp/checks"
    head -1 data/checks.txt > "$tmp/expected"
    cmp "$tmp/expected" "$tmp/checks"
fi
python3 build.py "$tmp/demo"
cmp "$tmp/demo" explore.html
python3 audit/ambiguity.py | tee "$tmp/ambiguity"
cmp data/ambiguity.txt "$tmp/ambiguity"
if [[ "$mode" == full ]]; then
    (cd audit && python3 -u check.py --full) | tee "$tmp/score"
    cmp data/score.txt "$tmp/score"
fi
echo 'GS69 checks passed.'
