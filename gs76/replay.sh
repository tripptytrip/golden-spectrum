#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
unset PYTHONOPTIMIZE
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
case "$*" in
  --quick) mode=quick ;;
  "") mode=full ;;
  --train) mode=train ;;
  *) echo 'Usage: bash replay.sh [--quick | --train]' >&2;exit 2;;
esac
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sha256sum --check --quiet plan.sha256 followup.sha256
python3 audit.py data >"$tmp/audit.txt"
cmp data/audit.txt "$tmp/audit.txt"
python3 build.py data "$tmp/explore.html" >"$tmp/viewer.txt"
cmp data/viewer.txt "$tmp/viewer.txt"
cmp explore.html "$tmp/explore.html"
cat "$tmp/viewer.txt"
if [[ "$mode" != quick ]];then
  if [[ "$mode" == train ]];then
    python3 train.py "$tmp" >"$tmp/training.txt"
    python3 train.py "$tmp" --more >"$tmp/extended-training.txt"
    for f in training.txt extended-training.txt;do cmp "data/$f" "$tmp/$f";done
    for f in models.json extended.json;do
      if cmp -s "data/$f" "$tmp/$f";then echo "Identical weights in $f"
      else echo "Numerical difference in $f. Checking recorded decisions and scores.";fi
    done
  else
    cp data/{models,extended}.json "$tmp/"
  fi
  cp data/rig.csv "$tmp/"
  python3 evaluate.py "$tmp" "$tmp/models.json" >"$tmp/results.txt"
  python3 evaluate.py "$tmp" "$tmp/models.json" "$tmp/extended.json" >"$tmp/fresh.txt"
  python3 rig.py "$tmp/rig.csv" "$tmp" "$tmp/models.json" >"$tmp/rig.txt"
  python3 extra.py "$tmp" "$tmp" >"$tmp/extra.txt"
  for f in scores.csv results.txt panels.json fresh-scores.csv fresh.txt fresh.json rig-scores.csv rig.txt rig-extended.csv revisit.csv extra.txt;do
    cmp "data/$f" "$tmp/$f"
  done
  cat "$tmp/extra.txt"
fi
echo "GS76 $mode replay passed."
