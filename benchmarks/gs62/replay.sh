#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset PYTHONOPTIMIZE
python=${PYTHON:-python3}
sha256sum -c --quiet SHA256SUMS
sha256sum -c plan.sha256
"$python" verify.py
if [[ -d ../../gs62/inputs && -d ../../gs60/inputs ]]; then
    stage=$(mktemp -d)
    trap 'rm -rf -- "$stage"' EXIT
    cp extract.py "$stage/"
    "$python" "$stage/extract.py" "$(cd ../.. && pwd)"
    diff -r inputs "$stage/inputs"
fi
case "${1:---quick}" in
    --quick) exit 0;;
    --full|--lapack) ;;
    *) echo "Usage: bash replay.sh [--quick | --full | --lapack]" >&2;exit 2;;
esac
out=${OUTPUT_DIR:-$(mktemp -d)}
mkdir -p -- "$out"
out=$(cd "$out" && pwd)
[[ "$out" != "$PWD" ]] || { echo "Choose another output directory." >&2;exit 1; }
echo "Saving new measurements in $out"
here=$PWD
cd "$out"
"$python" "$here/exact.py"
cmp "$here/exact.csv" exact.csv
"$python" "$here/sweep.py"
"$python" "$here/paired.py"
"$python" "$here/residual.py"
"$python" "$here/sensing.py"
if [[ ${1:---quick} == --lapack ]]; then
    "$python" "$here/mixed.py"
    "$python" "$here/variants.py"
fi
echo "Exact solutions matched. Approximate results can vary with library, build and processor."
