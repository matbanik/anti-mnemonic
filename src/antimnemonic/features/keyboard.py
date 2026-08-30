from __future__ import annotations

from antimnemonic.config import AppConfig
from antimnemonic.features.base import ConfiguredFeature, bounds_for
from antimnemonic.types import FeatureValue

# Orthogonal + diagonal neighbors on a standard US QWERTY grid (including number row).
_ROWS: tuple[str, ...] = (
    "1234567890",
    "QWERTYUIOP",
    "ASDFGHJKL",
    "ZXCVBNM",
)


def _coordinates() -> dict[str, tuple[int, int]]:
    coords: dict[str, tuple[int, int]] = {}
    for row_index, row in enumerate(_ROWS):
        # Stagger lower rows roughly like a physical keyboard.
        offset = 0 if row_index == 0 else row_index
        for col_index, char in enumerate(row):
            coords[char] = (row_index, col_index + offset)
    return coords


_COORDS = _coordinates()


def _adjacent(left: str, right: str) -> bool:
    a = _COORDS.get(left.upper())
    b = _COORDS.get(right.upper())
    if a is None or b is None:
        return False
    return max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1


class KeyboardFeature(ConfiguredFeature):
    """1 minus the fraction of consecutive pairs that are QWERTY-adjacent."""

    name = "keyboard_irregularity"

    def __init__(self, config: AppConfig) -> None:
        super().__init__(bounds_for(config, self.name))

    def is_available(self) -> bool:
        return True

    def score(self, candidate: str) -> FeatureValue:
        if len(candidate) < 2:
            return self.bound(0.0, "single character")
        adjacent = 0
        pairs = len(candidate) - 1
        for index in range(pairs):
            if _adjacent(candidate[index], candidate[index + 1]):
                adjacent += 1
        raw = 1.0 - (adjacent / pairs)
        return self.bound(raw, f"{adjacent}/{pairs} adjacent QWERTY pairs")
