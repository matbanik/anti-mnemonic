from __future__ import annotations

from collections.abc import Collection

from antimnemonic.config import AppConfig
from antimnemonic.features.base import ConfiguredFeature, bounds_for
from antimnemonic.types import FeatureValue


def _is_palindrome(text: str) -> bool:
    return text == text[::-1]


def _mirrored_halves(text: str) -> bool:
    mid = len(text) // 2
    if mid == 0:
        return False
    left = text[:mid]
    right = text[-mid:]
    return left == right[::-1]


def _alternating(text: str) -> bool:
    if len(text) < 4:
        return False
    return text[0::2] == text[0] * ((len(text) + 1) // 2) and text[1::2] == text[1] * (
        len(text) // 2
    )


def _repeat_run(text: str) -> bool:
    return any(text[index] == text[index + 1] for index in range(len(text) - 1))


def _chunk_hit(text: str, chunks: Collection[str]) -> str | None:
    upper = text.upper()
    for chunk in sorted(chunks, key=len, reverse=True):
        if chunk and chunk in upper:
            return chunk
    return None


class PatternAbsenceFeature(ConfiguredFeature):
    """1 minus the strongest memory-hook pattern (repeat, symmetry, chunk)."""

    name = "pattern_absence"

    def __init__(self, config: AppConfig, chunks: Collection[str]) -> None:
        super().__init__(bounds_for(config, self.name))
        self._chunks = frozenset(chunk.upper() for chunk in chunks)

    def is_available(self) -> bool:
        return True

    def score(self, candidate: str) -> FeatureValue:
        text = candidate.upper()
        hooks: list[tuple[str, float]] = []
        if _is_palindrome(text) and len(text) > 1:
            hooks.append(("palindrome", 1.0))
        if _mirrored_halves(text):
            hooks.append(("mirrored_halves", 0.85))
        if _alternating(text):
            hooks.append(("alternating", 0.8))
        if _repeat_run(text):
            hooks.append(("repeat_run", 0.9))
        hit = _chunk_hit(text, self._chunks)
        if hit is not None:
            hooks.append((f"chunk:{hit}", min(1.0, 0.4 + 0.15 * len(hit))))
        if not hooks:
            return self.bound(1.0, "no pattern hook")
        label, strength = max(hooks, key=lambda item: item[1])
        raw = 1.0 - strength
        return self.bound(raw, f"hook {label}={strength:.2f}")
