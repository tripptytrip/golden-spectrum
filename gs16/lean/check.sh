#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if ! command -v lean >/dev/null && [[ -f "$HOME/.elan/env" ]]; then
    source "$HOME/.elan/env"
fi
out=$(mktemp -d)
trap 'rm -rf -- "$out"' EXIT
lean --version
lean -DwarningAsError=true -o "$out/Bounds.olean" Bounds.lean
LEAN_PATH="$out" lean -DwarningAsError=true Audit.lean | tee "$out/report"
python3 - "$out/report" <<'PY'
import re, sys
from pathlib import Path
expected = ['Golden.GS16.'+n for n in re.findall(r'^theorem (\w+)', Path('Bounds.lean').read_text(), re.M)]
audit = Path(sys.argv[1]).read_text()
standard = {'propext', 'Classical.choice', 'Quot.sound'}
assert expected and len(expected) == len(set(expected))
for name in expected:
    r = re.search("'" + re.escape(name) + r"' depends on axioms:\s*\[([^\]]+)\]", audit)
    if r:
        if {k.strip() for k in r.group(1).split(',')} - standard:
            raise SystemExit('Unexpected dependency for ' + name)
    elif f"'{name}' does not depend on any axioms" not in audit:
        raise SystemExit('Unaudited theorem ' + name)
print('Dependency audit passed for all', len(expected), 'theorems.')
PY
