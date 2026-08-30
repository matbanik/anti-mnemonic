from __future__ import annotations

from collections.abc import Sequence

from antimnemonic.config import AppConfig, ConfigError
from antimnemonic.types import FEATURE_NAMES, Feature, ScoreResult

_EPS = 1e-12


def _unavailable_reason(feature: Feature) -> str:
    reason = getattr(feature, "unavailable_reason", None)
    if isinstance(reason, str) and reason:
        return reason
    return "unavailable"


class CompositeScorer:
    """Weighted sum of normalized features.

    Weight 0 or (weight 0 and unavailable) → contribution 0.
    Positive weight and unavailable → ConfigError at construction.
    """

    def __init__(self, config: AppConfig, features: Sequence[Feature]) -> None:
        self._config = config
        by_name = {feature.name: feature for feature in features}
        missing = [name for name in FEATURE_NAMES if name not in by_name]
        if missing:
            raise ValueError(f"missing features: {missing}")
        self._features = tuple(by_name[name] for name in FEATURE_NAMES)
        for feature in self._features:
            weight = self._config.weights[feature.name]
            if weight > 0 and not feature.is_available():
                raise ConfigError(
                    f"{feature.name} is required (weight {weight}) but unavailable: "
                    f"{_unavailable_reason(feature)}"
                )

    @property
    def config(self) -> AppConfig:
        return self._config

    def score(self, candidate: str) -> ScoreResult:
        plate = candidate.upper()
        raw: dict[str, float] = {}
        normalized: dict[str, float] = {}
        weights: dict[str, float] = {}
        contributions: dict[str, float] = {}
        available: dict[str, bool] = {}
        details: dict[str, str] = {}
        data_ids = (
            str(self._config.character_frequency_path.name),
            str(self._config.ngram_frequency_path.name),
            str(self._config.chunks_path.name),
        )
        model_ids: list[str] = []
        if self._config.kenlm_model_path:
            ident = self._config.kenlm_model_path
            if self._config.kenlm_model_sha256:
                ident = f"{ident}#sha256={self._config.kenlm_model_sha256}"
            model_ids.append(ident)

        for feature in self._features:
            configured_weight = self._config.weights[feature.name]
            is_on = feature.is_available() and configured_weight > 0
            available[feature.name] = is_on
            if not is_on:
                raw[feature.name] = 0.0
                normalized[feature.name] = 0.0
                weights[feature.name] = 0.0
                contributions[feature.name] = 0.0
                details[feature.name] = "disabled"
                continue
            value = feature.score(plate)
            raw[feature.name] = value.raw
            normalized[feature.name] = value.normalized
            weights[feature.name] = configured_weight
            contributions[feature.name] = configured_weight * value.normalized
            details[feature.name] = value.detail

        total = sum(contributions.values())
        return ScoreResult(
            candidate=plate,
            raw=raw,
            normalized=normalized,
            weights=weights,
            contributions=contributions,
            total=total,
            available=available,
            details=details,
            config_version=self._config.score_contract_version,
            config_digest=self._config.digest,
            data_ids=data_ids,
            model_ids=tuple(model_ids),
        )

    def rank(self, candidates: Sequence[str]) -> list[ScoreResult]:
        scored = [self.score(candidate) for candidate in candidates]
        scored.sort(key=lambda item: (-item.total, item.candidate))
        return scored


def contributions_match_total(result: ScoreResult) -> bool:
    return abs(result.contribution_sum() - result.total) <= _EPS
