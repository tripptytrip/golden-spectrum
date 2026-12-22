#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
w=$(mktemp -d)
trap 'rm -rf -- "$w"' EXIT
sha256sum -c plan.sha256
sha256sum -c inputs.sha256
python3 audit.py | tee "$w/audit.txt"
diff -u data/audit.txt "$w/audit.txt"
if [[ $# == 1 && "$1" == "--quick" ]]; then exit 0; fi
for file in generate direct; do
    g++ -std=c++20 -O3 -Wall -Wextra -Werror -fsanitize=signed-integer-overflow -fno-sanitize-recover=all "$file.cpp" -o "$w/$file"
done
"$w/generate" > "$w/observations"
python3 experiment.py "$w/observations" "$w/results" > "$w/log"
cp "$w/audit.txt" "$w/results/"
python3 check_raw.py "$w/direct" "$w/observations" | tee "$w/results/direct.txt"
diff -ru data "$w/results"
echo 'All regenerated counts, records, controls and arithmetic checks match.'
