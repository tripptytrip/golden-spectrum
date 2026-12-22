#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
w=$(mktemp -d)
trap 'rm -rf -- "$w"' EXIT
sha256sum --check plan.sha256
sha256sum --check inputs.sha256
python3 audit.py > "$w/results.json"
diff -u data/results.json "$w/results.json"
python3 squares.py > "$w/square.csv"
diff -u data/square.csv "$w/square.csv"
echo 'All six inverse calculations, the held-out challenges and the 40 squares agree.'
if [[ ${1:-} == --quick ]];then exit 0;fi
build_program() {
    g++ -std=c++20 -O3 -Wall -Wextra -Werror -fsanitize=signed-integer-overflow -fno-sanitize-recover=all "$1.cpp" -o "$w/$1"
}
build_program all_terms
for d in 8 10;do
    python3 starts.py "$d" > "$w/starts$d"
    "$w/all_terms" "$d" "$w/starts$d" < data/complete.txt | tee "$w/math$d"
    diff -u "data/math$d" "$w/math$d"
done
if [[ ${1:-} == --witnesses ]];then exit 0;fi
build_program observe
build_program direct
for d in 8 10;do
    "$w/observe" "$d" > "$w/observed$d" 2> "$w/stats$d"
    diff -u "data/stats$d" "$w/stats$d"
    "$w/direct" "$w/starts$d" < "$w/observed$d" | tee "$w/direct$d"
    diff -u "data/direct$d" "$w/direct$d"
done
python3 check_four.py "$w"
python3 prepare.py "$w" "$w/data"
# Compare decompressed bytes so different zlib versions agree.
python3 - "$w/data" <<'PY'
from pathlib import Path
import gzip,sys
for p in sorted(Path(sys.argv[1]).iterdir()):
    read=(lambda v:gzip.decompress(v.read_bytes())) if p.suffix=='.gz' else Path.read_bytes
    assert read(p)==read(Path('data')/p.name),p
PY
if [[ ${1:-} == --search ]];then
    build_program search
    "$w/search" 275000000 | python3 choose.py "$w"
    for d in 5 6;do diff -u "inputs/four$d.txt" "$w/four$d.txt";done
    build_program complete
    "$w/complete" 1150596991 > "$w/full.txt"
    diff -u data/complete.txt "$w/full.txt"
fi
echo 'Every regenerated observation, witness and check agrees.'
