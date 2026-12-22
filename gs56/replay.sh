#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
w=$(mktemp -d)
trap 'rm -rf -- "$w"' EXIT
sha256sum --check --quiet original.sha256
sha256sum --check --quiet predictions.sha256
sha256sum --check --quiet rectangle.sha256
out="$w/data"
mkdir "$out"
if [[ ${1:-} != --quick ]]; then
    for i in scan check extra walk;do
        g++ -O3 -std=c++20 -Wall -Wextra -Werror -fsanitize=signed-integer-overflow -fno-sanitize-recover=all "$i.cpp" -o "$w/$i"
    done
    "$w/scan" early > "$w/early" 2>"$out/early.log"
    python3 prepare.py early "$w/early" "$out"
    input="$out"
else
    input=data
fi
python3 recover.py "$input" "$w/fitted" > "$w/reconstruction.log"
diff -ru fitted "$w/fitted"
echo 'All six fits and all three prediction files reproduced before scoring.'
if [[ ${1:-} != --quick ]]; then
    "$w/scan" later > "$w/later" 2>"$out/later.log"
    python3 prepare.py later "$w/later" "$out"
    for d in 5 6 7; do
        python3 starts.py "$d" > "$w/start$d"
        for stage in early later;do
            "$w/check" "$d" "$w/start$d" < "$w/$stage"
        done
    done | tee "$out/direct.txt"
fi
python3 score.py "$input" "$w/fitted" > "$out/validation.json"
python3 cubes.py "$input" "$w/fitted" "$out/rounds.json" > "$w/cubes.log"
python3 cubes.py "$input" "$w/fitted" "$out/coherent.json" --strict > "$w/strict.log"
python3 shapes.py > "$out/shapes.csv"
python3 diagonals.py > "$out/diagonals.json"
python3 theory.py > "$out/theory.json"
python3 trees.py > "$out/trees.json"
if [[ ${1:-} != --quick ]];then
    "$w/extra" 426000000 > "$w/candidate"
    python3 rectangle.py "$input" "$w/candidate" | "$w/walk" "$w/start5" > "$out/rectangle.csv"
    echo 'All 27 witnesses verified by full recurrence walks.'
fi
if [[ ${1:-} == --quick ]];then
    for f in "$out"/*;do diff -u "data/$(basename "$f")" "$f";done
else
    diff -ru data "$out"
fi
echo 'All shape, cube, tree, holonomy, diagonal and validation checks agree.'
