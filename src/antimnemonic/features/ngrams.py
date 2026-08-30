from __future__ import annotations

from collections.abc import Mapping

from antimnemonic.config import AppConfig
from antimnemonic.features.base import ConfiguredFeature, bounds_for
from antimnemonic.types import FeatureValue


class NgramRarityFeature(ConfiguredFeature):
    """Mean rarity of character bigrams and trigrams vs a fixed frequency table."""

    name = "ngram_rarity"

    def __init__(self, config: AppConfig, frequencies: Mapping[str, float]) -> None:
        super().__init__(bounds_for(config, self.name))
        self._freq = {key.upper(): value for key, value in frequencies.items()}
        positive = [value for value in self._freq.values() if value > 0]
        self._unknown = (min(positive) / 10.0) if positive else 1e-6
        self._max = max(positive) if positive else 1.0

    def is_available(self) -> bool:
        return True

    def _rarity(self, gram: str) -> float:
        freq = self._freq.get(gram, self._unknown)
        return 1.0 - min(freq / self._max, 1.0)

    def score(self, candidate: str) -> FeatureValue:
        text = candidate.upper()
        rarities: list[float] = []
        if len(text) >= 2:
            rarities.extend(self._rarity(text[i : i + 2]) for i in range(len(text) - 1))
        if len(text) >= 3:
            rarities.extend(self._rarity(text[i : i + 3]) for i in range(len(text) - 2))
        if not rarities:
            return self.bound(0.0, "too short for n-grams")
        raw = sum(rarities) / len(rarities)
        return self.bound(raw, f"{len(rarities)} grams")
