from __future__ import annotations

from antimnemonic.config import AppConfig
from antimnemonic.features.base import ConfiguredFeature, bounds_for
from antimnemonic.types import FeatureValue


class DigitPositionFeature(ConfiguredFeature):
    """YAML table of anti-mnemonic scores by 0-based index of each digit."""

    name = "digit_position"

    def __init__(self, config: AppConfig) -> None:
        super().__init__(bounds_for(config, self.name))
        self._by_index = dict(config.digit_by_index)
        self._no_digit = config.digit_no_digit
        self._extra = config.digit_extra_index

    def is_available(self) -> bool:
        return True

    def score(self, candidate: str) -> FeatureValue:
        digits = [(index, char) for index, char in enumerate(candidate) if char.isdigit()]
        if not digits:
            return self.bound(self._no_digit, "no digit")
        values = [
            self._by_index.get(index, self._extra) for index, _char in digits
        ]
        raw = sum(values) / len(values)
        placed = ",".join(f"{char}@{index}" for index, char in digits)
        return self.bound(raw, placed)
