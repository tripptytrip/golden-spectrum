"""Build the offline viewer from the verified exponents. No browser dependencies."""
from pathlib import Path
from base64 import b64encode
import sys
root = Path(__file__).resolve().parent
raw = bytes.fromhex((root/'data/neighbours.hex').read_text())
assert len(raw) == 401*400 and max(x & 15 for x in raw) == 15
page = (root/'viewer.in').read_text()
assert page.count('@@DATA@@') == 1
out = Path(sys.argv[1]) if len(sys.argv) > 1 else root/'explore.html'
out.write_text(page.replace('@@DATA@@', b64encode(raw).decode('ascii')))
