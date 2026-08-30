from __future__ import annotations

from antimnemonic.config import AppConfig
from antimnemonic.features.base import ConfiguredFeature, bounds_for
from antimnemonic.types import FeatureValue


class PronounceabilityFeature(ConfiguredFeature):
    """High when the string is hard to verbalize (consonant runs, few nuclei)."""

    name = "unpronounceability"

    def __init__(self, config: AppConfig) -> None:
        super().__init__(bounds_for(config, self.name))
        self._vowels = set(config.vowels.upper())
        self._vowel_digits = set(config.digit_as_vowel.upper())

    def is_available(self) -> bool:
        return True

    def _is_nucleus(self, char: str) -> bool:
        return char in self._vowels or char in self._vowel_digits

    def score(self, candidate: str) -> FeatureValue:
        text = candidate.upper()
        if not text:
            return self.bound(0.0, "empty")
        nuclei = sum(1 for char in text if self._is_nucleus(char))
        longest = 0
        run = 0
        for char in text:
            if self._is_nucleus(char):
                run = 0
            else:
                run += 1
                longest = max(longest, run)
        vowel_gap = 1.0 - (nuclei / len(text))
        cluster = min(1.0, longest / max(len(text) - 1, 1))
        raw = 0.65 * vowel_gap + 0.35 * cluster
        return self.bound(raw, f"nuclei={nuclei} longest_cluster={longest}")
