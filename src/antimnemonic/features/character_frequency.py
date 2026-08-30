from __future__ import annotations

from collections.abc import Mapping

from antimnemonic.config import AppConfig
from antimnemonic.features.base import ConfiguredFeature, bounds_for
from antimnemonic.types import FeatureValue


class CharacterFrequencyFeature(ConfiguredFeature):
    """Mean per-character rarity. Invariant across permutations of one multiset."""

    name = "character_rarity"

    def __init__(self, config: AppConfig, frequencies: Mapping[str, float]) -> None:
        super().__init__(bounds_for(config, self.name))
        self._freq = {key.upper(): value for key, value in frequencies.items()}
        positive = [value for value in self._freq.values() if value > 0]
        self._max = max(positive) if positive else 1.0

    def is_available(self) -> bool:
        return True

    def score(self, candidate: str) -> FeatureValue:
        if not candidate:
            return self.bound(0.0, "empty")
        rarities: list[float] = []
        for char in candidate.upper():
            freq = self._freq.get(char, 0.0)
            rarities.append(1.0 - min(freq / self._max, 1.0))
        raw = sum(rarities) / len(rarities)
        return self.bound(raw, "mean per-character rarity vs table max")
