#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
unset PYTHONOPTIMIZE
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
case "$*" in
 --quick) mode=quick ;;
 "") mode=full ;;
 --train) mode=train ;;
 *) echo 'Usage: bash replay.sh [--quick | --train]' >&2; exit 2 ;;
esac
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sha256sum --check --quiet plan.sha256 test-plan.sha256 frozen.sha256
python3 check.py data >"$tmp/check.txt"
cmp data/check.txt "$tmp/check.txt"
cat "$tmp/check.txt"
python3 build.py data "$tmp/explore.html" >"$tmp/viewer.txt"
cmp data/viewer.txt "$tmp/viewer.txt"
cmp explore.html "$tmp/explore.html"
if [[ "$mode" != quick ]];then
    if [[ "$mode" == train ]];then
        python3 train.py "$tmp" >"$tmp/fit.txt"
        for f in weights.json training.json fit.txt;do cmp data/"$f" "$tmp/$f";done
        echo "Training repeated. Identical weights."
    else
        cp data/{training,weights}.json "$tmp/"
    fi
    python3 cases.py "$tmp" "$tmp" >"$tmp/cases.txt"
    for f in archives.json key.json cases.txt;do cmp data/"$f" "$tmp/$f";done
    mkdir "$tmp/reader"
    cp panels.py model.py reader.py "$tmp/"{weights,archives}.json "$tmp/reader/"
    (cd "$tmp/reader" && python3 reader.py . ../predictions.json)
    cmp data/predictions.json "$tmp/predictions.json"
    python3 audit.py "$tmp" "$tmp" >"$tmp/results.txt"
    python3 openings.py "$tmp/weights.json" "$tmp/openings.json" >"$tmp/openings.txt"
    python3 ladder.py "$tmp/weights.json" --full >"$tmp/ladder.txt"
    for f in results.txt benchmark.json decisions.csv openings.json openings.txt ladder.txt; do cmp data/"$f" "$tmp/$f";done
    if [[ "$mode" == train ]];then
        python3 controls.py "$tmp" "$tmp" >"$tmp/controls.txt"
        for f in controls.csv controls.txt;do cmp data/"$f" "$tmp/$f";done
    fi
    head -3 "$tmp/results.txt"
fi
echo "GS78 $mode replay passed."
