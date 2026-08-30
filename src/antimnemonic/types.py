from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

FEATURE_NAMES: tuple[str, ...] = (
    "character_rarity",
    "ngram_rarity",
    "linguistic_rarity",
    "unpronounceability",
    "pattern_absence",
    "keyboard_irregularity",
    "digit_position",
    "visual_confusability",
)


@dataclass(frozen=True, slots=True)
class FeatureValue:
    """One feature's raw measurement and contract-normalized unit score."""

    raw: float
    normalized: float
    detail: str = ""


@dataclass(frozen=True, slots=True)
class ScoreResult:
    """Authoritative per-candidate score used by rank, export, and explain.

    Normalization is candidate-local (fixed bounds in YAML). Re-scoring a
    single plate with the same config digest must match its ranked row.
    """

    candidate: str
    raw: Mapping[str, float]
    normalized: Mapping[str, float]
    weights: Mapping[str, float]
    contributions: Mapping[str, float]
    total: float
    available: Mapping[str, bool]
    details: Mapping[str, str]
    config_version: int
    config_digest: str
    data_ids: tuple[str, ...] = field(default_factory=tuple)
    model_ids: tuple[str, ...] = field(default_factory=tuple)

    def contribution_sum(self) -> float:
        return sum(self.contributions.values())

    def model_sha256(self) -> str:
        marker = "#sha256="
        for ident in self.model_ids:
            if marker in ident:
                return ident.split(marker, 1)[1]
        return ""


@runtime_checkable
class Feature(Protocol):
    """Backend-neutral scorer. Unavailable backends report is_available() False.

    The composite owns execution, weights, and contribution assembly.
    Positive-weight unavailable features fail closed at construction.
    Features must not import CLI code.
    """

    name: str

    def is_available(self) -> bool: ...

    def score(self, candidate: str) -> FeatureValue: ...
