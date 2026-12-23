#!/usr/bin/env bash
# Requires the pinned Lean version and Python 3.
set -euo pipefail
cd -- "$(dirname -- "$0")"
if ! command -v lean >/dev/null && [ -f "$HOME/.elan/env" ]; then
    source "$HOME/.elan/env"
fi
out=$(mktemp -d)
trap 'rm -rf -- "$out"' EXIT
lean --version
lean -DwarningAsError=true Selection.lean | tee "$out/audit"
python3 - "$out/audit" <<'PY'
import re, sys
from pathlib import Path
expected = re.findall(r'^#print axioms (\S+)', Path('Selection.lean').read_text(), re.M)
audit = Path(sys.argv[1]).read_text()
standard = {'propext', 'Classical.choice', 'Quot.sound'}
for name in expected:
    item = re.search("'" + re.escape(name) + r"' depends on axioms:\s*\[([^\]]+)\]", audit)
    if not item:
        if f"'{name}' does not depend on any axioms" in audit:
            continue
        raise SystemExit('Selection audit entry for ' + name)
    extra = {k.strip() for k in item.group(1).split(',')} - standard
    if extra:
        raise SystemExit(f'Unexpected axioms for {name} {sorted(extra)}')
if not expected:
    raise SystemExit('Empty audit')
print('All', len(expected), 'declarations passed the dependency audit.')
PY
