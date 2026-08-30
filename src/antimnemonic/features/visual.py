from __future__ import annotations

from antimnemonic.config import AppConfig
from antimnemonic.features.base import ConfiguredFeature, bounds_for
from antimnemonic.types import FeatureValue

_PAIRS: tuple[tuple[str, str], ...] = (
    ("B", "8"),
    ("O", "0"),
    ("I", "1"),
    ("Z", "2"),
    ("S", "5"),
    ("G", "6"),
)


class VisualFeature(ConfiguredFeature):
    """Confusable glyph pairs; closer positions score higher (association hook)."""

    name = "visual_confusability"

    def __init__(self, config: AppConfig) -> None:
        super().__init__(bounds_for(config, self.name))

    def is_available(self) -> bool:
        return True

    def score(self, candidate: str) -> FeatureValue:
        text = candidate.upper()
        hits: list[str] = []
        total = 0.0
        for left, right in _PAIRS:
            if left not in text or right not in text:
                continue
            distance = min(
                abs(i - j)
                for i, a in enumerate(text)
                if a == left
                for j, b in enumerate(text)
                if b == right
            )
            total += 1.0 / (1.0 + distance)
            hits.append(f"{left}/{right}@{distance}")
        if not hits:
            return self.bound(0.0, "no confusable pair")
        raw = min(1.0, total / len(_PAIRS))
        return self.bound(raw, ", ".join(hits))
