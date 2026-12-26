"""Use the preceding study's numerical tools from either local or public checkout."""

import sys
from pathlib import Path

PREVIOUS = Path(__file__).resolve().parent.parent / "unknown-model"
if not PREVIOUS.is_dir():
    raise FileNotFoundError(PREVIOUS)
sys.path.insert(0, str(PREVIOUS))
