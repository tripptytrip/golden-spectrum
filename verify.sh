#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
mode=${1:---quick}
case "$mode" in
  --quick|--full|--search) ;;
  *) echo 'Usage: bash verify.sh [--quick | --full | --search]' >&2; exit 2 ;;
esac
for study in gs54 gs55 gs56 gs57 gs58 gs59 gs60 gs61 gs62 gs63 gs64 gs65 gs66 gs67 gs68 gs69 gs70 gs71 gs72 gs73 gs74 gs75 gs76 gs77 gs78 gs79 gs80; do
  echo "Checking $study"
  (cd "$study" && sha256sum --check --quiet SHA256SUMS)
  if [[ "$mode" == --quick && "$study" == gs57 ]]; then
    bash "$study/replay.sh" --summary
  elif [[ "$mode" == --quick ]]; then
    bash "$study/replay.sh" --quick
  elif [[ "$mode" == --search && "$study" == gs55 ]]; then
    bash "$study/replay.sh" --search
  else
    bash "$study/replay.sh"
  fi
done
python3 check_bridge.py
python3 check_witnesses.py
echo "Golden Spectrum $mode checks passed."
