#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
case "$*" in
  --quick) mode=quick;;
  --single) mode=single;;
  "") mode=full;;
  *) echo "Usage: bash replay.sh [--quick | --single]" >&2; exit 2;;
esac
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sha256sum -c plan.sha256 holdout.sha256
python3 controls.py "$tmp" > "$tmp/controls.txt"
for f in controls.txt corners.txt bend.csv folds.csv;do cmp "data/$f" "$tmp/$f";done
echo 'The folded pairs, bent grid and GS69 control agree.'
if [[ "$mode" != quick ]];then
    python3 batch.py "$tmp" >"$tmp/batch.txt"
    for f in batch.txt {development,holdout}{,-primes}.txt;do cmp "data/$f" "$tmp/$f";done
    python3 single.py "$tmp" "$tmp/single.json"
    cmp data/single.json "$tmp/single.json"
    echo 'Both one-clock batches reproduced.'
fi
if [[ "$mode" == full ]];then
    python3 collect.py "$tmp" >"$tmp/measurement.txt"
    cmp data/measurement.txt "$tmp/measurement.txt"
    g++ -O3 -std=c++20 four.cpp -o "$tmp/four"
    for file in data/{9,401}-*.txt;do
        name=$(basename "$file" .txt)
        cmp "$file" "$tmp/$name.txt"
        "$tmp/four" "${name##*-}" "$tmp/$name.txt" "$tmp/$name.rel" >"$tmp/$name.hist"
        cmp "data/$name.hist" "$tmp/$name.hist"
    done
    python3 recover.py "$tmp" "$tmp/inferred.json" "$tmp" > "$tmp/results.txt"
    cmp data/inferred.json "$tmp/inferred.json"
else
    python3 recover.py data data/inferred.json >"$tmp/results.txt"
fi
cmp data/results.txt "$tmp/results.txt"
cat "$tmp/results.txt"
if [[ "$mode" == quick ]];then
    python3 score.py data >"$tmp/scores.txt"
    head -n -1 data/scores.txt >"$tmp/want"
else
    python3 score.py data --full >"$tmp/scores.txt"
    cp data/scores.txt "$tmp/want"
fi
cmp "$tmp/scores.txt" "$tmp/want"
cat "$tmp/scores.txt"
python3 build.py "$tmp/demo"
cmp explore.html "$tmp/demo"
echo 'GS70 checks passed.'
