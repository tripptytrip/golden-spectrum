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
sha256sum --check --quiet plan.sha256 test-plan.sha256
if [[ "$mode" == quick ]];then
    input=data
else
    input="$tmp"
    python3 prepare.py "$tmp"
    python3 expanded.py "$tmp"
    for f in history.json key.json extra-history.json extra-key.json;do cmp "data/$f" "$tmp/$f";done
    python3 sample.py "$tmp" "$tmp" >"$tmp/samples.txt"
    cmp data/samples.txt "$tmp/samples.txt"
    cmp data/samples.csv "$tmp/samples.csv"
    if [[ "$mode" == train ]];then
        jobs=${GS77_JOBS:-2}
        mkdir "$tmp/fit"
        cp train.py learn.py pool.py ablate.py "$tmp/fit/"
        python3 evidence.py "$tmp" "$tmp/fit/alternative.json"
        python3 twins.py "$tmp" "$tmp/fit/partner.json"
        cp "$tmp/"{history,extra-history}.json "$tmp/fit/"
        (
          cd "$tmp/fit"
          python3 pool.py history.json fits.jsonl "$jobs" >train.log
          python3 pool.py extra-history.json extra.jsonl "$jobs" >extra.log
          python3 pool.py alternative.json alternative.jsonl "$jobs" >alternative.log
          python3 pool.py partner.json partner.jsonl "$jobs" >partner.log
          python3 ablate.py history.json interventions.jsonl
          for f in fits extra alternative interventions partner;do gzip -nc9 "$f.jsonl" >"../$f.jsonl.gz";done
        )
        cmp data/training.txt "$tmp/fit/train.log"
        for f in fits extra alternative interventions partner;do
            if cmp -s <(gzip -dc "data/$f.jsonl.gz") <(gzip -dc "$tmp/$f.jsonl.gz");then
                echo "Identical fitted weights for $f"
            else echo "Weights differ for $f. Checking decisions.";fi
        done
    else
        cp data/*.gz "$tmp/"
    fi
fi
python3 score.py "$input" "$tmp" >"$tmp/results.txt"
python3 evidence.py "$input" >"$tmp/evidence.txt"
python3 expanded.py "$input" "$tmp" >"$tmp/extra.txt"
python3 parity.py "$input" >"$tmp/parity.txt"
cmp data/parity.txt "$tmp/parity.txt"
python3 twins.py "$input" >"$tmp/twins.txt"
cmp data/twins.txt "$tmp/twins.txt"
python3 build.py "$input" "$tmp/explore.html" >"$tmp/viewer.txt"
for f in scores.csv results.txt evidence.txt pairs.csv extra.txt viewer.txt;do cmp "data/$f" "$tmp/$f";done
cmp explore.html "$tmp/explore.html"
grep -A3 '^fresh 48' "$tmp/results.txt"
cat "$tmp/extra.txt"
echo "GS77 $mode replay passed."
