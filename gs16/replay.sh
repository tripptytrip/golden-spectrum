#!/usr/bin/env bash
# All writes go to a temporary directory.
set -euo pipefail
cd -- "$(dirname -- "$0")"
src=$PWD
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
cp -r note "$temp/"
cd "$temp"
python3 -IB "$src/bounds.py" > bounds.txt
python3 -IB "$src/witness.py" > witness.txt
python3 -IB "$src/verify_tables.py"
for f in bounds.txt witness.txt primes.csv words.csv distances.csv adjacency.csv layers.csv
do
    cmp "$f" "$src/$f"
done
cat bounds.txt witness.txt
for arg in "$@"
do
    case "$arg" in
        --project)
            python3 -IB "$src/witness.py" "$src/.." | tail -1
            ;;
        --paper)
            bash note/build.sh
            python3 -IB "$src/verify_tables.py" optimal.pdf
            python3 -IB "$src/verify_tables.py" "$src/optimal.pdf"
            if cmp -s optimal.pdf "$src/optimal.pdf"; then
                echo 'Rebuilt PDF is byte-identical.'
            else
                echo 'PDF bytes differ. Both sets of printed tables passed.'
            fi
            ;;
        --lean)
            bash "$src/lean/check.sh" > audit.txt
            tail -1 audit.txt
            ;;
        *) echo "Unknown option $arg" >&2; exit 1;;
    esac
done
