"""Fixed design. Pseudorandom streams are indexed by study split and case."""

from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SIZES = {"train": 640, "valid": 160, "test": 400, "transfer": 160, "missing": 80, "native": 24}
NAMES = ("power", "exponential", "exponential_area")
FAMILIES = tuple(combinations(NAMES, 2))
TRANSFER = (("linear", "power"), ("logarithmic", "power"), ("linear", "exponential"))
NOISE = ((4, 0.60), (20, 0.35))


def specs(split):
    pairs = TRANSFER if split == "transfer" else FAMILIES
    for k, pair in enumerate(pairs):
        actual = [next(law for law in NAMES if law not in pair)] if split == "missing" else pair
        for truth in actual:
            for n, s in NOISE:
                for rep in range(SIZES[split]):
                    yield pair, truth, n, s, rep


def stream(split, i):
    return [231226810, list(SIZES).index(split) + 1, i]
